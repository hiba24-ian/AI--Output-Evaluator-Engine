import unittest
from src.comparison_report import run_comparison
from src.holdout_benchmark import run_holdout


class ComparisonReportTests(unittest.TestCase):
    def test_comparison(self):
        report = run_comparison()
        self.assertFalse(report["unseen"])
        self.assertEqual(report["sample_count"], 8)
        methods = report["methods"]
        self.assertEqual(set(methods), {"keyword", "exact", "accepted", "template"})
        self.assertEqual(methods["accepted"]["metrics"], run_holdout()["metrics"])
        self.assertAlmostEqual(methods["accepted"]["metrics"]["f1"], 2 / 3)
        self.assertEqual(methods["template"]["metrics"]["f1"], 1.0)
        for method in methods.values():
            m = method["metrics"]
            self.assertEqual(sum(m[k] for k in ("tp", "tn", "fp", "fn")), 8)
            self.assertEqual(len(method["disagreements"]), m["fp"] + m["fn"])
