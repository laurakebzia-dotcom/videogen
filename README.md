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


## Telegram + GitHub Copilot control

Control this repository from a private Telegram chat through scheduled GitHub Actions polling.

### Commands
- `/status` — repository and latest workflow status
- `/build` — start the existing Build Short workflow
- `/copilot <task>` — run GitHub Copilot CLI against this repository
- `/logs` — show the latest Actions run

### Required repository secrets
Create these under **Settings → Secrets and variables → Actions**:
- `TELEGRAM_BOT_TOKEN` — token from Telegram's @BotFather
- `TELEGRAM_CHAT_ID` — your numeric private chat ID

The Copilot workflow uses the Actions `GITHUB_TOKEN` with `copilot-requests: write`. This requires GitHub Copilot CLI access to be enabled for the repository owner's Copilot seat. If GitHub rejects this authentication, configure a fine-grained token with Copilot Requests permission as `COPILOT_GITHUB_TOKEN` and update the workflow environment.

The Telegram poller runs every five minutes (scheduled workflows are not real-time). It stores its update cursor in the repository Actions variable `TELEGRAM_UPDATE_OFFSET`; its workflow therefore needs `actions: write`.

Only messages from the configured chat ID are executed. Copilot changes are pushed to a dedicated branch and opened as a pull request for review before merging. Review AI-generated commits before relying on them in production.

### Setup
1. Create a bot with Telegram @BotFather.
2. Send `/start` to your bot and obtain your numeric chat ID (for example through @userinfobot).
3. Add the two repository secrets above.
4. In GitHub, open **Actions** and enable workflows if prompted.
5. Run **Telegram Control** once manually, then message the bot with `/help`.

The Telegram controller is a polling integration, not an always-on server; response time depends on GitHub Actions scheduling.
