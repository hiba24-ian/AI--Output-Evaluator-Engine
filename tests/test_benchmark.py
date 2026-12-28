import unittest
from src.benchmark import accepted_answer_match, classification_metrics, run_benchmark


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
        self.assertEqual(result["sample_count"], 16)
        self.assertEqual(result["metrics"]["f1"], .5)
        self.assertEqual(result["disagreements"], ["en-2", "ar-2", "en-4", "ar-4", "en-7", "en-8", "ar-7", "ar-8"])

    def test_language_slices(self):
        result = run_benchmark()
        slices = result["by_language"]
        self.assertEqual(set(slices), {"ar", "en"})
        for language, group in slices.items():
            self.assertEqual(group["sample_count"], 8)
            self.assertEqual(group["metrics"]["f1"], .5)
            self.assertEqual(group["disagreements"],
                             [language + "-2", language + "-4", language + "-7", language + "-8"])
        for key in ("tp", "fp", "fn", "tn"):
            self.assertEqual(sum(g["metrics"][key] for g in slices.values()),
                             result["metrics"][key])

    def test_error_details(self):
        result = run_benchmark()
        errors = result["errors"]
        self.assertEqual([e["id"] for e in errors], result["disagreements"])
        self.assertEqual(sum(e["error_type"] == "false_positive" for e in errors),
                         result["metrics"]["fp"])
        self.assertEqual(sum(e["error_type"] == "false_negative" for e in errors),
                         result["metrics"]["fn"])
        for error in errors:
            self.assertNotEqual(error["expected_pass"], error["predicted_pass"])
            self.assertEqual(error["language"], error["id"].split("-")[0])
            self.assertEqual(error["error_type"],
                             "false_positive" if error["predicted_pass"] else "false_negative")

    def test_exact_match_baseline(self):
        result = run_benchmark()
        baseline = result["exact_match_baseline"]
        self.assertEqual((baseline["tp"], baseline["fp"], baseline["fn"], baseline["tn"]),
                         (4, 0, 4, 8))
        self.assertEqual(baseline["precision"], 1.0)
        self.assertAlmostEqual(baseline["f1"], 2 / 3)
        self.assertEqual(result["metrics"]["f1"], .5)

    def test_accepted_answer_match(self):
        self.assertTrue(accepted_answer_match(" AUTOMOBILE ", "car", ("automobile",)))
        self.assertTrue(accepted_answer_match("بَيْت", "منزل", ("بيت",)))
        self.assertFalse(accepted_answer_match("car is not correct", "car", ("automobile",)))
        self.assertFalse(accepted_answer_match("automobile", "car"))
        self.assertFalse(accepted_answer_match("", ""))

    def test_accepted_answer_baseline(self):
        result = run_benchmark()
        baseline = result["accepted_answer_baseline"]
        self.assertEqual((baseline["tp"], baseline["fp"], baseline["fn"], baseline["tn"]),
                         (8, 0, 0, 8))
        self.assertEqual(baseline["f1"], 1.0)
        self.assertAlmostEqual(result["exact_match_baseline"]["f1"], 2 / 3)
