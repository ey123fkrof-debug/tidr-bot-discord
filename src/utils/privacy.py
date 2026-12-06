from __future__ import annotations

import re
from collections.abc import Iterable

URL_PATTERN = re.compile(r"https?://\S+", re.IGNORECASE)
MENTION_PATTERN = re.compile(r"<@!?(\d+)>|<@&(\d+)>|<#(\d+)>")


def anonymize_messages(messages: Iterable[tuple[int, str]]) -> list[str]:
    identities: dict[int, str] = {}
    anonymized: list[str] = []
    for user_id, message in messages:
        label = identities.setdefault(user_id, f"User_{len(identities) + 1}")
        anonymized.append(f"{label}: {message}")
    return anonymized


def clean_message_content(content: str) -> str:
    content = MENTION_PATTERN.sub("[mention]", content)
    return re.sub(r"\s+", " ", content).strip()


def extract_urls(messages: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    urls: list[str] = []
    for message in messages:
        for match in URL_PATTERN.findall(message):
            url = match.rstrip(".,!?;:)>]")
            if url not in seen:
                seen.add(url)
                urls.append(url)
    return urls
