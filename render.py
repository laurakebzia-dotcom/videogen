#!/usr/bin/env python3
"""Build a 9:16 narrated Short from project.json."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"
WORK = ROOT / "work"
SCENES_DIR = ROOT / "assets" / "scenes"
WIDTH, HEIGHT = 1080, 1920


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/Library/Fonts/Arial Bold.ttf" if bold else "/Library/Fonts/Arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def make_placeholder(path: Path, index: int, total: int, caption: str, description: str) -> None:
    image = Image.new("RGB", (WIDTH, HEIGHT))
    pixels = image.load()
    # A distinct dark cinematic gradient for each scene.
    palettes = [(9, 18, 39), (28, 13, 42), (10, 35, 48), (37, 19, 26), (19, 25, 44), (34, 17, 20)]
    base = palettes[(index - 1) % len(palettes)]
    for y in range(HEIGHT):
        shade = int(48 * (y / HEIGHT))
        row = tuple(min(255, c + shade) for c in base)
        for x in range(WIDTH):
            glow = int(18 * (1 - abs(x - WIDTH * 0.5) / (WIDTH * 0.5)))
            pixels[x, y] = tuple(min(255, c + glow) for c in row)

    draw = ImageDraw.Draw(image, "RGBA")
    draw.ellipse((150, 380, 930, 1160), fill=(0, 0, 0, 45), outline=(120, 190, 255, 55), width=5)
    draw.rounded_rectangle((90, 1320, 990, 1710), radius=42, fill=(0, 0, 0, 150), outline=(120, 190, 255, 100), width=3)
    title_font = font(66, True)
    body_font = font(34)
    words = caption.upper().split()
    lines, line = [], ""
    for word in words:
        candidate = (line + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=title_font)[2] > 820 and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    y = 1400 - (len(lines) * 78) // 2
    for line in lines:
        box = draw.textbbox((0, 0), line, font=title_font)
        draw.text(((WIDTH - (box[2] - box[0])) / 2, y), line, font=title_font, fill=(245, 249, 255, 255))
        y += 82
    # Description is intentionally subtle: it makes the placeholder useful as a storyboard card.
    short = description[:100]
    draw.text((110, 1760), short, font=body_font, fill=(190, 205, 225, 220))
    draw.text((90, 90), f"VIDEOGEN  •  SCENE {index:02d}/{total:02d}", font=font(28, True), fill=(145, 205, 255, 235))
    image.save(path, quality=95)


def generate_voice(text: str, destination: Path) -> bool:
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    voice_id = os.getenv("ELEVENLABS_VOICE_ID", "").strip()
    if not api_key or not voice_id:
        print("WARNING: ElevenLabs secrets missing; rendering a silent video.")
        return False
    model_id = os.getenv("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")
    response = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
        headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
        json={"text": text, "model_id": model_id, "voice_settings": {"stability": 0.48, "similarity_boost": 0.78}},
        timeout=180,
    )
    response.raise_for_status()
    destination.write_bytes(response.content)
    return True


def main() -> int:
    project_path = ROOT / "project.json"
    project = json.loads(project_path.read_text(encoding="utf-8"))
    narration = project.get("narration", "").strip()
    scenes = project.get("scenes", [])
    if not narration or not scenes:
        raise ValueError("project.json must contain narration and at least one scene")

    for binary in ("ffmpeg", "ffprobe"):
        if not shutil.which(binary):
            raise RuntimeError(f"{binary} is required. Install FFmpeg and retry.")

    OUTPUT.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)
    SCENES_DIR.mkdir(parents=True, exist_ok=True)

    audio_path = WORK / "narration.mp3"
    has_audio = generate_voice(narration, audio_path)

    target = int(project.get("target_duration_seconds", 45))
    # Use narration duration when available; otherwise use the requested target.
    duration = float(target)
    if has_audio:
        probe = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)
        ], text=True).strip()
        duration = max(float(probe), 1.0)

    scene_duration = duration / len(scenes)
    concat_file = WORK / "concat.txt"
    with concat_file.open("w", encoding="utf-8") as listing:
        for index, scene in enumerate(scenes, start=1):
            image_path = SCENES_DIR / f"scene-{index:02d}.png"
            if not image_path.exists():
                make_placeholder(image_path, index, len(scenes), scene.get("caption", f"Scene {index}"), scene.get("description", ""))
            listing.write(f"file '{image_path.as_posix()}'\n")
            listing.write(f"duration {scene_duration:.4f}\n")
        # concat demuxer needs the last file repeated for the final duration.
        listing.write(f"file '{(SCENES_DIR / f'scene-{len(scenes):02d}.png').as_posix()}'\n")

    silent_video = WORK / "silent.mp4"
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-vf", f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,crop={WIDTH}:{HEIGHT},format=yuv420p",
        "-r", "30", "-t", f"{duration:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
        str(silent_video)
    ])

    final_path = OUTPUT / "short.mp4"
    if has_audio:
        run(["ffmpeg", "-y", "-i", str(silent_video), "-i", str(audio_path),
             "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
             "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(final_path)])
    else:
        shutil.copy2(silent_video, final_path)

    print(f"Created: {final_path}")
    print(f"Duration target: {target}s | scenes: {len(scenes)} | narration: {'ElevenLabs' if has_audio else 'silent'}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
