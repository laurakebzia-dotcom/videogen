# VideoGen — Shorts Factory

A starter pipeline for producing 9:16 narrated story Shorts (45 seconds by default).

## What it does
- Reads a story and scene list from `project.json`.
- Generates Indonesian narration through the ElevenLabs Text-to-Speech API.
- Creates placeholder scene artwork when you have not supplied scene images yet.
- Renders a vertical MP4 with FFmpeg.

> This is the first working scaffold. AI scene-image/video generation and one-click publishing are planned follow-ups; this version uses supplied images or generated placeholder cards.

## Requirements
- Python 3.11+
- FFmpeg and FFprobe installed and available on PATH
- An ElevenLabs API key

## Run locally
1. Copy `.env.example` to `.env` and add your ElevenLabs API key.
2. Set `ELEVENLABS_VOICE_ID` to the voice you want to use.
3. Edit `project.json` with your story and scenes.
4. Install dependencies: `pip install -r requirements.txt`
5. Run: `python render.py`

The output is written to `output/short.mp4`.

## GitHub Actions
Add repository secrets `ELEVENLABS_API_KEY` and `ELEVENLABS_VOICE_ID`, then run **Build Short** from the Actions tab. The workflow uploads the MP4 as an artifact.

## Project structure
- `project.json` — title, narration, and scene descriptions
- `assets/scenes/` — optional scene images named `scene-01.png`, etc.
- `render.py` — TTS, placeholder-art generation, and FFmpeg rendering
- `.env.example` — required environment variables

## Notes
Do not commit API keys or generated private assets. Use only media you own or have permission to use.
