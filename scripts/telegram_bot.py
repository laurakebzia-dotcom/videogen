#!/usr/bin/env python3
"""Scheduled Telegram command poller for the VideoGen GitHub repository."""
import json, os, subprocess, urllib.error, urllib.parse, urllib.request, html

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
API = "https://api.telegram.org/bot" + BOT_TOKEN
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
GH_TOKEN = os.environ.get("GITHUB_TOKEN", "")
REPOSITORY = os.environ["GITHUB_REPOSITORY"]
VARIABLE = "TELEGRAM_UPDATE_OFFSET"


def telegram(method, payload=None):
    req = urllib.request.Request(f"{API}/{method}", data=urllib.parse.urlencode(payload or {}).encode())
    with urllib.request.urlopen(req, timeout=35) as response:
        result = json.loads(response.read())
    if not result.get("ok"):
        raise RuntimeError(f"Telegram API error in {method}")
    return result["result"]


def github(method, path, payload=None):
    url = "https://api.github.com/repos/" + REPOSITORY + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {GH_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            body = response.read()
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise


def get_offset():
    item = github("GET", f"/actions/variables/{VARIABLE}")
    return int(item["value"]) if item and str(item.get("value", "")).isdigit() else None


def save_offset(value):
    current = github("GET", f"/actions/variables/{VARIABLE}")
    if current is None:
        github("POST", "/actions/variables", {"name": VARIABLE, "value": str(value)})
    else:
        github("PATCH", f"/actions/variables/{VARIABLE}", {"value": str(value)})


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True, stderr=subprocess.STDOUT).strip()


def send(message):
    telegram("sendMessage", {"chat_id": CHAT_ID, "text": message, "disable_web_page_preview": "true"})


def handle(message):
    parts = message.strip().split(maxsplit=1)
    command = parts[0].split("@")[0].lower()
    argument = parts[1].strip() if len(parts) > 1 else ""
    if command in ("/start", "/help"):
        send("🎬 VideoGen Control\n/status — status repository dan Actions\n/build — render video 9:16\n/copilot tugas — jalankan GitHub Copilot\n/logs — lihat workflow terakhir")
    elif command == "/status":
        repo = json.loads(gh("api", f"repos/{REPOSITORY}"))
        runs = json.loads(gh("api", f"repos/{REPOSITORY}/actions/runs?per_page=1"))
        latest = runs.get("workflow_runs", [])
        last = latest[0] if latest else None
        status = f"{last.get('name')} — {last.get('status')}/{last.get('conclusion')}" if last else "Belum ada run"
        send(f"📦 {REPOSITORY}\nBranch: {repo.get('default_branch', 'main')}\nVisibility: {repo.get('visibility', 'unknown')}\nActions terakhir: {status}")
    elif command == "/build":
        gh("workflow", "run", "build-short.yml", "--ref", "main")
        send("🎞️ Build Short masuk antrean GitHub Actions. Notifikasi dikirim setelah selesai.")
    elif command == "/copilot":
        if len(argument) < 8:
            send("Gunakan: /copilot jelaskan tugas coding yang ingin dikerjakan")
            return
        if len(argument) > 3000:
            send("Tugas terlalu panjang. Maksimum 3000 karakter.")
            return
        gh("workflow", "run", "copilot-task.yml", "--ref", "main", "-f", "task=" + argument)
        send("🤖 Tugas diteruskan ke GitHub Copilot. Notifikasi dikirim setelah workflow selesai.")
    elif command == "/logs":
        runs = json.loads(gh("api", f"repos/{REPOSITORY}/actions/runs?per_page=1"))
        latest = runs.get("workflow_runs", [])
        if not latest:
            send("Belum ada workflow run.")
        else:
            run = latest[0]
            send(f"🧾 {run.get('name', 'Workflow')}\nStatus: {run.get('status')}\nHasil: {run.get('conclusion')}\n{run.get('html_url', '')}")
    else:
        send("Perintah tidak dikenal. Ketik /help.")


def main():
    if not BOT_TOKEN or not CHAT_ID:
        print("Telegram bot belum aktif: isi TELEGRAM_BOT_TOKEN dan TELEGRAM_CHAT_ID pada GitHub Actions Secrets.")
        return
    offset = get_offset()
    params = {"timeout": 0, "allowed_updates": json.dumps(["message"])}
    if offset is not None:
        params["offset"] = offset
    for update in telegram("getUpdates", params):
        next_offset = int(update["update_id"]) + 1
        message = update.get("message", {})
        chat = message.get("chat", {})
        if str(chat.get("id", "")) == CHAT_ID:
            text = message.get("text", "")
            if text:
                try:
                    handle(text)
                except Exception as exc:
                    send("❌ Perintah gagal: " + html.escape(str(exc))[:700])
        save_offset(next_offset)


if __name__ == "__main__":
    main()
