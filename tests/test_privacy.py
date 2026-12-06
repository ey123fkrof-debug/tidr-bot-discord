import unittest

from src.utils.privacy import (
    anonymize_messages,
    clean_message_content,
    extract_urls,
)


class PrivacyTests(unittest.TestCase):
    def test_anonymize_stably_replaces_user_ids(self) -> None:
        self.assertEqual(
            anonymize_messages([(42, "hello"), (7, "hi"), (42, "again")]),
            ["User_1: hello", "User_2: hi", "User_1: again"],
        )

    def test_clean_message_removes_discord_id_mentions(self) -> None:
        self.assertEqual(
            clean_message_content("hey <@123> see <#456>  now"),
            "hey [mention] see [mention] now",
        )

    def test_extract_urls_deduplicates_and_trims_punctuation(self) -> None:
        self.assertEqual(
            extract_urls(["see https://example.com/a, and https://example.com/a"]),
            ["https://example.com/a"],
        )


if __name__ == "__main__":
    unittest.main()
