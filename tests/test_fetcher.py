import asyncio
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

import discord

from src.services.fetcher import fetch_conversation


class FakeChannel:
    def __init__(self, messages: list[SimpleNamespace]) -> None:
        self.messages = messages

    async def history(self, limit: int, oldest_first: bool):
        self.history_options = (limit, oldest_first)
        for message in self.messages:
            yield message


def make_message(
    user_id: int,
    name: str,
    content: str,
    *,
    bot: bool = False,
) -> SimpleNamespace:
    return SimpleNamespace(
        author=SimpleNamespace(id=user_id, display_name=name, bot=bot),
        content=content,
        type=discord.MessageType.default,
        attachments=[],
        stickers=[],
        reference=None,
        id=user_id,
        created_at=datetime.now(timezone.utc),
    )


class FetcherTests(unittest.TestCase):
    def test_anonymizes_and_filters_bot_commands_and_empty_messages(self) -> None:
        channel = FakeChannel(
            [
                make_message(1, "Alice", "hello <@22>"),
                make_message(2, "Bot", "bot response", bot=True),
                make_message(3, "Bob", "/help"),
                make_message(4, "Empty", ""),
                make_message(1, "Alice", "follow-up"),
            ]
        )
        conversation = asyncio.run(fetch_conversation(channel, 20, anonymize=True))

        self.assertEqual(conversation.message_count, 2)
        self.assertEqual(
            conversation.lines,
            ("User_1: hello [mention]", "User_1: follow-up"),
        )
        self.assertEqual(channel.history_options, (20, True))

    def test_non_anonymized_messages_include_display_names(self) -> None:
        channel = FakeChannel([make_message(1, "Alice", "hello")])
        conversation = asyncio.run(fetch_conversation(channel, 10, anonymize=False))
        self.assertEqual(conversation.lines, ("Alice: hello",))


if __name__ == "__main__":
    unittest.main()
