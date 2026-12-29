import unittest
from src.benchmark import EXAMPLES, ACCEPTED_ALTERNATIVES
from src.holdout_benchmark import HOLDOUT, run_holdout


class HoldoutTests(unittest.TestCase):
    def test_disjoint_prompts_and_balanced_labels(self):
        self.assertFalse({r[1] for r in HOLDOUT} &
                         ({r[1] for r in EXAMPLES} | set(ACCEPTED_ALTERNATIVES)))
        self.assertEqual(len({r[0] for r in HOLDOUT}), len(HOLDOUT))
        for lang in ("ar", "en"):
            labels = [r[-1] for r in HOLDOUT if r[0].startswith(lang + "-")]
            self.assertEqual(labels.count(True), 2)
            self.assertEqual(labels.count(False), 2)

    def test_holdout_metrics(self):
        result = run_holdout()
        self.assertEqual(result["sample_count"], 8)
        m = result["metrics"]
        self.assertEqual((m["tp"], m["fp"], m["fn"], m["tn"]), (2, 0, 2, 4))
        self.assertEqual(m["accuracy"], .75)
        self.assertAlmostEqual(m["f1"], 2 / 3)
        self.assertEqual(result["disagreements"], ["en-h3", "ar-h3"])
