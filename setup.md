# Setup and Deployment Guide

This guide explains how to configure and run the TL;DR Discord bot. The bot, commands, and documentation are in English.

## Requirements

- Python 3.11 or newer and Git.
- A Discord application and bot token.
- An API key from one supported AI provider, or a local Ollama installation.
- An internet-connected computer or server. Docker is optional.

## 1. Create and invite the Discord bot

1. Create an application in the [Discord Developer Portal](https://discord.com/developers/applications), add a bot, and copy its token.
2. Under **Bot → Privileged Gateway Intents**, enable **Message Content Intent**.
3. Under **OAuth2 → URL Generator**, select both `bot` and `applications.commands`.
4. Grant these bot permissions: `View Channels`, `Read Message History`, `Send Messages`, `Send Messages in Threads`, and `Embed Links`.
5. Open the generated invite URL and add the bot to your server.

Treat the bot token like a password. Do not share it or commit it to GitHub. If exposed, reset it in the Developer Portal.

## 2. Install the project

In Terminal (macOS/Linux) or PowerShell (Windows):

```bash
git clone https://github.com/ey123fkrof-debug/tidr-bot-discord.git
cd tidr-bot-discord
python3 -m venv .venv
```

Activate the virtual environment:

**macOS/Linux**

```bash
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the requirements:

```bash
python -m pip install -r requirements.txt
```

Create your private environment file:

**macOS/Linux**

```bash
cp .env.example .env
```

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

Open `.env` in a text editor. This file is ignored by Git; do not share or commit it.

## 3. Configure an AI provider

Choose one service and set `LLM_PROVIDER`, `LLM_API_KEY`, and `LLM_MODEL` in `.env`.

| Service | `LLM_PROVIDER` | Where to get an API key |
| --- | --- | --- |
| ChatGPT / OpenAI API | `openai` | OpenAI platform |
| Claude / Anthropic API | `anthropic` | Anthropic Console |
| Gemini API | `gemini` | Google AI Studio |
| Groq API | `groq` | Groq Console |
| OpenRouter | `openrouter` | OpenRouter |
| Local Ollama | `ollama` | No cloud API key required |

For hosted providers, choose a model ID currently available to your account and enter it as `LLM_MODEL`. Model availability changes, so use the provider's current model list. A ChatGPT subscription and OpenAI API billing are separate.

Example configuration for OpenAI:

```dotenv
DISCORD_BOT_TOKEN=your-discord-bot-token
LLM_PROVIDER=openai
LLM_API_KEY=your-provider-api-key
LLM_MODEL=gpt-4o-mini
```

For Claude, Gemini, Groq, or OpenRouter, use the matching provider name and API key. The application automatically selects the official endpoint for each provider.

Optional settings:

```dotenv
LLM_BASE_URL=
OLLAMA_BASE_URL=http://localhost:11434/v1
DEFAULT_MESSAGE_COUNT=50
DEFAULT_ANONYMIZE=false
LLM_MAX_INPUT_CHARS=12000
DISCORD_GUILD_ID=
```

- `LLM_BASE_URL`: optional custom endpoint for an OpenAI-compatible provider.
- `OLLAMA_BASE_URL`: Ollama's OpenAI-compatible API URL.
- `DEFAULT_MESSAGE_COUNT`: default number of messages to scan, from 10 to 200.
- `DEFAULT_ANONYMIZE`: set to `true` to replace usernames before sending messages to the AI.
- `LLM_MAX_INPUT_CHARS`: approximate maximum input characters sent per model request before chunking.
- `DISCORD_GUILD_ID`: optional server ID for faster command registration during development. Leave empty for global command registration.

### Ollama (local AI)

1. Install Ollama from [ollama.com](https://ollama.com/) and start its service.
2. Download a model your computer can run, for example: `ollama pull llama3.1`.
3. Set the following in `.env`:

```dotenv
LLM_PROVIDER=ollama
LLM_API_KEY=
LLM_MODEL=llama3.1
OLLAMA_BASE_URL=http://localhost:11434/v1
```

Keep the Ollama service running while the bot is using it. Local Ollama can require significant memory and processing power; a hosted provider can be easier on a small computer.

## 4. Start and test

With the virtual environment active and `.env` configured, run:

```bash
python -m src.bot
```

The bot connects to Discord and registers `/tldr`. Try the command in a server text channel or thread with at least five usable messages.

## Where should the bot run?

### On your own computer

This is the easiest way to test the bot. Keep the terminal process running, and keep the computer awake and connected to the internet. Closing the terminal or shutting down your computer stops the bot. This works with hosted AI APIs and with Ollama.

### On an always-on server

For a community bot that should stay online, deploy it on a VPS, home server, or container host that supports long-running Python processes or Docker. Check pricing and policies with the host you choose. Store the Discord token and AI key in the host's secret/environment-variable settings, not in source control or public logs.

With a hosted AI API, the bot server needs outbound internet access. For Ollama, the Ollama server must be reachable from where the bot runs.

### With Docker Compose

Install Docker and start its daemon (for example, launch Docker Desktop). Create and configure `.env`, then run:

```bash
docker compose up -d --build
docker compose logs -f bot
```

Stop the service with:

```bash
docker compose down
```

Alternatively, build and run the image directly:

```bash
docker build -t tldr-discord-bot .
docker run -d --name tldr-discord-bot --restart unless-stopped --env-file .env tldr-discord-bot
```

Inside Docker, `localhost` refers to the container. To connect a container to Ollama running on the host, set `OLLAMA_BASE_URL` to a host address reachable from Docker, such as `http://host.docker.internal:11434/v1` where supported.

## Troubleshooting

- **`/tldr` does not appear:** Confirm the bot was invited with the `applications.commands` scope. Global commands can take time to update. Set `DISCORD_GUILD_ID` to your server ID during development.
- **The bot cannot read messages:** Check its channel permissions and enable Message Content Intent in the Developer Portal.
- **Public summary posting fails:** Check `Send Messages`, `Send Messages in Threads`, and `Embed Links`.
- **AI request fails:** Check the selected provider, API key, current model ID, account access, and usage quota. For Ollama, check that its service is running and the model has been downloaded.
- **Docker cannot build or start:** Make sure Docker Desktop or the Docker Engine is running. Installing the Docker CLI alone is not enough.

## Privacy

The bot does not save discussion history to a database. It sends selected messages to the AI provider configured by the server owner. Anonymization replaces usernames, but cannot remove personal information that appears in message text or links. Use the bot only where server members and administrators are comfortable with this processing.
