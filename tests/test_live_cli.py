import os
import unittest
from unittest.mock import patch

from main import build_parser, live_provider


class LiveCLITests(unittest.TestCase):
    def test_default_is_offline(self):
        args = build_parser().parse_args([])
        self.assertFalse(args.live_api)
        self.assertIsNone(args.mock_responses)

    def test_modes_are_exclusive(self):
        with self.assertRaises(SystemExit):
            build_parser().parse_args(["--live-api", "--mock-responses", "fixtures.json"])

    @patch.dict(os.environ, {}, clear=True)
    @patch("main.ChatAPIProvider")
    def test_missing_configuration(self, provider):
        with self.assertRaisesRegex(ValueError, "Live mode requires"):
            live_provider()
        provider.assert_not_called()

    @patch.dict(os.environ, {
        "LLM_API_ENDPOINT": "https://example.invalid/chat/completions",
        "LLM_MODEL": "test-model",
        "LLM_API_KEY": "fake-key",
    }, clear=True)
    @patch("main.ChatAPIProvider")
    def test_environment_configuration(self, provider):
        self.assertIs(live_provider(), provider.return_value)
        provider.assert_called_once_with(
            "https://example.invalid/chat/completions", "test-model", "fake-key"
        )
