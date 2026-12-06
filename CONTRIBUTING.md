# Contributing

Thanks for helping improve TL;DR Discord Bot.

## Before opening an issue

- Search existing issues for the same problem or request.
- Include reproduction steps and relevant error messages.
- Remove Discord bot tokens, API keys, and private message content from reports.

## Pull requests

1. Keep changes focused and explain the user-visible behavior.
2. Add or update tests when behavior changes.
3. Run `python -m unittest discover -s tests -v`.
4. Update the README when setup, configuration, permissions, or behavior changes.
5. Never include credentials, real user conversation data, or unrelated formatting changes.

## Local setup

Install dependencies with `python -m pip install -r requirements.txt`. Runtime secrets belong in `.env`, which is ignored by Git; use `.env.example` to document new settings.
