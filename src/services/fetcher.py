from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import discord

from src.utils.privacy import anonymize_messages, clean_message_content


@dataclass(frozen=True)
class Conversation:
    lines: tuple[str, ...]
    message_count: int
    start_time: datetime | None
    end_time: datetime | None


async def fetch_conversation(
    channel: discord.TextChannel | discord.Thread,
    count: int,
    anonymize: bool,
) -> Conversation:
    raw_messages = [
        message
        async for message in channel.history(limit=count, oldest_first=True)
    ]
    usable: list[tuple[int, str, int, str, datetime]] = []
    for message in raw_messages:
        if message.author.bot or message.type is not discord.MessageType.default:
            continue

        content = clean_message_content(message.content)
        if content.startswith("/"):
            continue
        attachment_links = [attachment.url for attachment in message.attachments]
        sticker_names = [sticker.name for sticker in message.stickers]
        details = [content] if content else []
        details.extend(f"[attachment: {url}]" for url in attachment_links)
        details.extend(f"[sticker: {name}]" for name in sticker_names)
        if not details:
            continue

        if message.reference and message.reference.message_id:
            details.insert(0, "[reply]")
        usable.append(
            (
                message.author.id,
                " ".join(details),
                message.id,
                message.author.display_name,
                message.created_at,
            )
        )

    if anonymize:
        formatted = anonymize_messages(
            (user_id, text) for user_id, text, _, _, _ in usable
        )
    else:
        formatted = [
            f"{display_name}: {text}"
            for _, text, _, display_name, _ in usable
        ]

    return Conversation(
        lines=tuple(formatted),
        message_count=len(usable),
        start_time=usable[0][4] if usable else None,
        end_time=usable[-1][4] if usable else None,
    )
