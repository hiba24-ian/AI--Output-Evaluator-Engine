import unittest

from src.providers import MockProvider, generate_cases


class ProviderTests(unittest.TestCase):
    def test_bilingual_fixtures(self):
        provider = MockProvider({"Hello": "Hi", "مرحبا": "أهلاً"})
        self.assertEqual(provider.generate("Hello"), "Hi")
        self.assertEqual(provider.generate("مرحبا"), "أهلاً")

    def test_missing_prompt_fails_explicitly(self):
        with self.assertRaises(ValueError):
            MockProvider({}).generate("unknown")

    def test_invalid_fixture(self):
        with self.assertRaises(TypeError):
            MockProvider({"hello": 123})

    def test_generation_preserves_original(self):
        cases = [{"id": "1", "prompt": "Hello", "model_output": "old"}]
        generated = generate_cases(cases, MockProvider({"Hello": "new"}))
        self.assertEqual(generated[0]["model_output"], "new")
        self.assertEqual(generated[0]["id"], "1")
        self.assertEqual(cases[0]["model_output"], "old")
