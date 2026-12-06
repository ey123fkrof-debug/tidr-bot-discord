import unittest

from src.config import Settings
from src.services.summarizer import (
    AnthropicProvider,
    OpenAIProvider,
    PROVIDER_BASE_URLS,
    create_provider,
)


def make_settings(
    provider: str,
    *,
    base_url: str | None = None,
    api_key: str | None = "test-key",
) -> Settings:
    return Settings(
        discord_bot_token="discord-test-token",
        llm_provider=provider,
        llm_api_key=api_key,
        llm_model="test-model",
        llm_base_url=base_url,
        ollama_base_url="http://localhost:11434/v1",
        default_message_count=50,
        default_anonymize=False,
        llm_max_input_chars=12000,
        discord_guild_id=None,
    )


class ProviderTests(unittest.TestCase):
    def test_selects_anthropic_provider_for_claude(self) -> None:
        self.assertIsInstance(create_provider(make_settings("anthropic")), AnthropicProvider)

    def test_selects_openai_provider_for_chatgpt(self) -> None:
        provider = create_provider(make_settings("openai"))
        self.assertIsInstance(provider, OpenAIProvider)
        self.assertEqual(str(provider.client.base_url), "https://api.openai.com/v1/")

    def test_selects_configured_compatible_endpoints(self) -> None:
        for name, endpoint in PROVIDER_BASE_URLS.items():
            with self.subTest(provider=name):
                provider = create_provider(make_settings(name))
                self.assertIsInstance(provider, OpenAIProvider)
                self.assertEqual(str(provider.client.base_url), endpoint.rstrip("/") + "/")

    def test_custom_compatible_endpoint_takes_precedence(self) -> None:
        provider = create_provider(
            make_settings("groq", base_url="https://api.example.test/v1")
        )
        self.assertIsInstance(provider, OpenAIProvider)
        self.assertEqual(
            str(provider.client.base_url), "https://api.example.test/v1/"
        )

    def test_ollama_does_not_require_api_key(self) -> None:
        provider = create_provider(make_settings("ollama", api_key=None))
        self.assertIsInstance(provider, OpenAIProvider)
        self.assertEqual(
            str(provider.client.base_url), "http://localhost:11434/v1/"
        )


if __name__ == "__main__":
    unittest.main()
