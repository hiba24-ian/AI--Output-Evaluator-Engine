import unittest
from src.evaluator import LLMEvaluator


class BilingualTests(unittest.TestCase):
    def evaluate(self, output, keywords):
        evaluator = LLMEvaluator.__new__(LLMEvaluator)
        evaluator.keyword_threshold = 1.0
        return evaluator.evaluate_case(dict(id="bilingual", prompt="test",
            model_output=output, expected_keywords=keywords, min_length=0))

    def test_arabic_marks_and_tatweel(self):
        self.assertTrue(self.evaluate("مَرْحَـبًا", ["مرحبا"])["passed"])

    def test_english_canonical_unicode(self):
        self.assertTrue(self.evaluate("CAFE\u0301", ["café"])["passed"])

    def test_distinct_arabic_letters(self):
        self.assertFalse(self.evaluate("علم", ["ألم"])["passed"])

    def test_duplicate_normalized_keywords(self):
        result = self.evaluate("سلام", ["سلام", "سَلَام"])
        self.assertEqual(result["duplicate_expected_keywords"], ["سَلَام"])

    def test_marks_only_rejected(self):
        with self.assertRaises(ValueError):
            self.evaluate("anything", ["َ"])
