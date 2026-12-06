import asyncio
import unittest

from src.models import SummaryResult
from src.services.summarizer import LLMProvider, parse_summary_response, summarize


class FakeProvider(LLMProvider):
    def __init__(self) -> None:
        self.prompts: list[str] = []

    async def complete(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return (
            '{"summary":"The team discussed a plan.",'
            '"decisions":["Use the proposed plan."],"links":[],"open_questions":[]}'
        )


class SummaryParserTests(unittest.TestCase):
    def test_parses_json_fence_and_strips_empty_list_items(self) -> None:
        result = parse_summary_response(
            '```json\n{"summary":"  The team agreed.  ","decisions":[" ship "," "],'
            '"links":[],"open_questions":[]}\n```'
        )
        self.assertEqual(result.summary, "The team agreed.")
        self.assertEqual(result.decisions, ["ship"])

    def test_falls_back_to_plain_text(self) -> None:
        result = parse_summary_response("A plain-text model response.")
        self.assertEqual(result.summary, "A plain-text model response.")
        self.assertEqual(result.decisions, [])

    def test_rejects_empty_structured_summary_and_uses_fallback(self) -> None:
        result = parse_summary_response('{"summary":" ","decisions":[]}')
        self.assertEqual(result.summary, '{"summary":" ","decisions":[]}')

    def test_model_rejects_blank_summary(self) -> None:
        with self.assertRaises(ValueError):
            SummaryResult(summary=" ", decisions=[])

    def test_long_discussion_is_chunked_and_synthesized(self) -> None:
        provider = FakeProvider()
        result = asyncio.run(summarize(provider, ("first", "second"), 10))
        self.assertEqual(len(provider.prompts), 3)
        self.assertIn("Synthesize", provider.prompts[-1])
        self.assertEqual(result.summary, "The team discussed a plan.")


if __name__ == "__main__":
    unittest.main()
