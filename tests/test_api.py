import unittest

try:
    from fastapi.testclient import TestClient
except ImportError:
    TestClient = None


@unittest.skipIf(TestClient is None, "Install requirements-api.txt for API tests")
class APITests(unittest.TestCase):
    def setUp(self):
        from src.api import app
        self.client = TestClient(app)
        self.case = dict(id="ar", prompt="Say hello", model_output="مَرْحَبًا",
                         expected_keywords=["مرحبا"], min_length=1)

    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_bilingual(self):
        response = self.client.post("/evaluate", json=self.case)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["result"]["passed"])
        self.assertFalse(response.json()["semantic_accuracy_assessed"])

    def test_failed_match(self):
        response = self.client.post("/evaluate", json={**self.case, "model_output": "no"})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["result"]["passed"])

    def test_invalid_input(self):
        for change in ({"min_length": -1}, {"expected_keywords": ["َ"]},
                       {"keyword_threshold": 2}, {"min_length": True}):
            with self.subTest(change=change):
                self.assertEqual(self.client.post("/evaluate", json={**self.case, **change}).status_code, 422)
