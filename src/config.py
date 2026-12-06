from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _read_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized not in {"true", "false"}:
        raise ValueError(f"{name} must be 'true' or 'false'")
    return normalized == "true"


@dataclass(frozen=True)
class Settings:
    discord_bot_token: str
    llm_provider: str
    llm_api_key: str | None
    llm_model: str
    llm_base_url: str | None
    ollama_base_url: str
    default_message_count: int
    default_anonymize: bool
    llm_max_input_chars: int
    discord_guild_id: int | None

    @classmethod
    def from_env(cls) -> Settings:
        token = os.getenv("DISCORD_BOT_TOKEN", "").strip()
        if not token:
            raise ValueError("DISCORD_BOT_TOKEN is required")

        provider = os.getenv("LLM_PROVIDER", "openai").strip().lower()
        providers = {"anthropic", "openai", "gemini", "groq", "openrouter", "ollama"}
        if provider not in providers:
            raise ValueError(
                "LLM_PROVIDER must be anthropic, openai, gemini, groq, openrouter, or ollama"
            )

        api_key = os.getenv("LLM_API_KEY", "").strip() or None
        if provider != "ollama" and not api_key:
            raise ValueError("LLM_API_KEY is required for the selected provider")

        count = int(os.getenv("DEFAULT_MESSAGE_COUNT", "50"))
        if not 10 <= count <= 200:
            raise ValueError("DEFAULT_MESSAGE_COUNT must be between 10 and 200")

        max_chars = int(os.getenv("LLM_MAX_INPUT_CHARS", "12000"))
        if max_chars < 1000:
            raise ValueError("LLM_MAX_INPUT_CHARS must be at least 1000")

        raw_guild_id = os.getenv("DISCORD_GUILD_ID", "").strip()
        guild_id = int(raw_guild_id) if raw_guild_id else None
        return cls(
            discord_bot_token=token,
            llm_provider=provider,
            llm_api_key=api_key,
            llm_model=os.getenv("LLM_MODEL", "gpt-4o-mini").strip(),
            llm_base_url=(
                os.getenv("LLM_BASE_URL", "").strip()
                or os.getenv("OPENAI_BASE_URL", "").strip()
                or None
            ),
            ollama_base_url=os.getenv(
                "OLLAMA_BASE_URL", "http://localhost:11434/v1"
            ).strip(),
            default_message_count=count,
            default_anonymize=_read_bool("DEFAULT_ANONYMIZE", False),
            llm_max_input_chars=max_chars,
            discord_guild_id=guild_id,
        )
