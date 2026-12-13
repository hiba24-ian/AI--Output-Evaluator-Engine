import io
import json
import unittest
from urllib.error import URLError

from src.chat_api import ChatAPIProvider
from src.providers import generate_cases


class ChatAPIProviderTests(unittest.TestCase):
    def provider(self, transport):
        return ChatAPIProvider("https://example.invalid/chat/completions",
                               "test-model", "fake-key", transport=transport)

    def test_request_and_bilingual_output(self):
        def transport(request, timeout):
            payload = json.loads(request.data)
            self.assertEqual(payload["model"], "test-model")
            self.assertEqual(payload["messages"][0]["content"], "مرحبا")
            self.assertEqual(request.get_method(), "POST")
            self.assertEqual(request.get_header("Authorization"), "Bearer fake-key")
            self.assertEqual(timeout, 30)
            return io.BytesIO(json.dumps({"choices": [{"message": {
                "content": "أهلاً"}}]}).encode())
        cases = [{"prompt": "مرحبا", "model_output": "old"}]
        result = generate_cases(cases, self.provider(transport))
        self.assertEqual(result[0]["model_output"], "أهلاً")
        self.assertEqual(cases[0]["model_output"], "old")

    def test_invalid_response(self):
        with self.assertRaisesRegex(ValueError, "invalid output"):
            self.provider(lambda *a, **k: io.BytesIO(b'{}')).generate("Hi")

    def test_network_error_is_sanitized(self):
        def fail(*a, **k):
            raise URLError("private details")
        with self.assertRaises(ValueError) as caught:
            self.provider(fail).generate("Hi")
        self.assertNotIn("private details", str(caught.exception))

    def test_reject_insecure_endpoint(self):
        with self.assertRaises(ValueError):
            ChatAPIProvider("http://example.invalid", "model", "fake-key")
