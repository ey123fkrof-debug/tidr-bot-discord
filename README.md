# TL;DR Discord Bot

[![Tests](https://github.com/eyalbr2209-wq/tldr-discord-bot/actions/workflows/tests.yml/badge.svg)](https://github.com/eyalbr2209-wq/tldr-discord-bot/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/github/license/eyalbr2209-wq/tldr-discord-bot)](LICENSE)

An open-source Discord bot that summarizes recent channel and thread discussions with `/tldr`. Results are structured, private by default, and can be shared publicly with one click. Choose Claude (Anthropic), ChatGPT (OpenAI), Gemini, Groq, OpenRouter, or a local Ollama server.

## Features

- `/tldr` reads the most recent 10–200 messages in a server text channel or thread.
- Summaries include the main points, decisions, links/resources, and open questions.
- Private-by-default response with optional public posting and a share button.
- Regenerate the summary without fetching a new message range.
- Optional stable per-request username anonymization before content reaches the model.
- One-step provider selection for Claude, ChatGPT, Gemini, Groq, OpenRouter, and Ollama.
- Long discussions are chunked and merged; message text is held only in memory.
- Per-channel 20-second cooldown and clear permission/error messages.

## Requirements

- Python 3.11 or newer.
- A Discord application and bot token.
- An API key for your chosen provider, or a running Ollama service.

## Discord setup

1. Create an application in the [Discord Developer Portal](https://discord.com/developers/applications), add a bot, and copy its token.
2. Enable **Message Content Intent** under **Bot → Privileged Gateway Intents**.
3. Generate an OAuth2 invite URL with the `bot` and `applications.commands` scopes. Grant the bot `View Channels`, `Read Message History`, `Send Messages`, `Send Messages in Threads`, and `Embed Links`.
4. Invite it to your server. Keep the bot token private and never commit `.env`.

The bot synchronizes the `/tldr` command globally by default. Set `DISCORD_GUILD_ID` to synchronize to a single development server for quicker command updates.

## Install and run

```bash
git clone https://github.com/eyalbr2209-wq/tldr-discord-bot.git
cd tldr-discord-bot
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Set the required values in `.env`, then start the bot:

```bash
python -m src.bot
```

### Provider configuration

| Provider | `LLM_PROVIDER` | Required settings |
| --- | --- | --- |
| ChatGPT (OpenAI) | `openai` | `LLM_API_KEY`, `LLM_MODEL` |
| Claude (Anthropic) | `anthropic` | `LLM_API_KEY`, `LLM_MODEL` |
| Gemini | `gemini` | `LLM_API_KEY`, `LLM_MODEL` |
| Groq | `groq` | `LLM_API_KEY`, `LLM_MODEL` |
| OpenRouter | `openrouter` | `LLM_API_KEY`, `LLM_MODEL` |
| Ollama | `ollama` | `LLM_MODEL`, optional `OLLAMA_BASE_URL` |

For hosted providers, choose a currently available model ID from that provider's dashboard and set it in `LLM_MODEL`. Gemini, Groq, and OpenRouter use their official OpenAI-compatible API endpoints automatically. To use a compatible gateway or custom endpoint, set `LLM_BASE_URL`.

Ollama uses its OpenAI-compatible `/v1` API. For Docker, `localhost` refers to the container; set `OLLAMA_BASE_URL` to a host-reachable Ollama address such as `http://host.docker.internal:11434/v1`.

See [setup.md](setup.md) for a step-by-step installation guide, provider setup, and local-versus-server deployment advice.

Other environment options:

| Variable | Default | Description |
| --- | --- | --- |
| `DEFAULT_MESSAGE_COUNT` | `50` | Default number of recent messages to fetch (10–200). |
| `DEFAULT_ANONYMIZE` | `false` | Whether to replace usernames with `User_1`, `User_2`, etc. |
| `LLM_MAX_INPUT_CHARS` | `12000` | Approximate maximum characters per model request before chunking. |
| `DISCORD_GUILD_ID` | unset | Optional server ID for fast guild-only command synchronization. |

## Usage

- `/tldr` — summarize the latest 50 messages privately.
- `/tldr count:100` — scan up to 100 recent messages.
- `/tldr public:true` — post the result publicly.
- `/tldr anonymize:true` — hide usernames from the AI provider for this request.

The command accepts 10–200 messages and requires at least five usable messages after filtering. Its cooldown is one request per channel every 20 seconds. Private summaries include **Share to Channel** and **Regenerate** buttons; buttons expire after 15 minutes and are restricted to the requesting user.

## Docker

The project includes a Compose file for quick setup:

```bash
docker compose up -d --build
docker compose logs -f bot
```

To stop it, run `docker compose down`.

You can also run the image directly:

```bash
docker build -t tldr-discord-bot .
docker run --rm --env-file .env tldr-discord-bot
```

For detailed provider setup, local versus server deployment, and troubleshooting, see [setup.md](setup.md).

## Privacy and limitations

- This bot does not persist conversation history. Fetched message text stays in memory for the request and for the lifetime of the interactive summary controls (up to 15 minutes), then is released.
- When anonymization is enabled, usernames are replaced before messages are sent to the configured model. Message contents, links, and other identifying details may still contain personal information.
- Discord still supplies the bot with message content, and selected LLM providers receive the discussion text. Review their privacy terms and obtain any required consent before enabling the bot.
- Image, audio, and other attachment contents are not analyzed; attachment URLs and sticker names may be included as context.
- Summaries are AI-generated and may be incomplete or incorrect. Verify important decisions against the original discussion.

## Development

```bash
python -m unittest discover -s tests -v
```

Pull requests and bug reports are welcome. Please do not include bot tokens or provider API keys in issues, logs, or test fixtures.

## License

Released under the [MIT License](LICENSE).
