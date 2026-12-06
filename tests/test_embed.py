import unittest
from datetime import datetime, timezone

from src.commands.tldr import build_embed
from src.models import SummaryResult
from src.services.fetcher import Conversation


class EmbedTests(unittest.TestCase):
    def test_summary_embed_stays_within_field_and_description_limits(self) -> None:
        conversation = Conversation(
            lines=(),
            message_count=10,
            start_time=datetime.now(timezone.utc),
            end_time=datetime.now(timezone.utc),
        )
        result = SummaryResult(
            summary="summary " * 500,
            decisions=["decision " * 100] * 8,
            links=["https://example.com/" + "x" * 250] * 8,
            open_questions=["question " * 100] * 8,
        )
        embed = build_embed("general", result, conversation, "test-model", 1.2)
        self.assertLessEqual(len(embed.description or ""), 2800)
        self.assertTrue(all(len(field.value) <= 800 for field in embed.fields))
        total_chars = (
            len(embed.title or "")
            + len(embed.description or "")
            + sum(len(field.name) + len(field.value) for field in embed.fields)
            + len(embed.footer.text if embed.footer else "")
        )
        self.assertLessEqual(total_chars, 6000)


if __name__ == "__main__":
    unittest.main()
