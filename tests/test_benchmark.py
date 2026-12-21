import unittest
from src.benchmark import classification_metrics, run_benchmark


class BenchmarkTests(unittest.TestCase):
    def test_confusion_matrix(self):
        result = classification_metrics([True, True, False, False],
                                        [True, False, True, False])
        self.assertEqual(result, dict(tp=1, fp=1, fn=1, tn=1,
                                     precision=.5, recall=.5, f1=.5, accuracy=.5))

    def test_undefined_metrics(self):
        result = classification_metrics([], [])
        for key in ("precision", "recall", "f1", "accuracy"):
            self.assertIsNone(result[key])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            classification_metrics([True], [])
        with self.assertRaises(ValueError):
            classification_metrics([1], [True])

    def test_bilingual_benchmark(self):
        result = run_benchmark()
        self.assertEqual(result["sample_count"], 8)
        self.assertEqual(result["metrics"]["f1"], .5)
        self.assertEqual(result["disagreements"], ["en-2", "ar-2", "en-4", "ar-4"])
