"""Compare four offline baselines on the same known synthetic challenge set.

Run: python -m src.comparison_report
This is a diagnostic comparison, not an unseen evaluation.
"""
import json
from src.benchmark import ACCEPTED_ALTERNATIVES, accepted_answer_match, classification_metrics
from src.evaluator import LLMEvaluator, _keyword_key, _normalize_whitespace
from src.holdout_benchmark import HOLDOUT
from src.short_answer_templates import template_match


def run_comparison():
    cases = [dict(id=i, prompt=p, model_output=o, expected_keywords=[k],
                  min_length=1) for i, p, o, k, _ in HOLDOUT]
    evaluator = LLMEvaluator.from_cases(cases, keyword_threshold=1.0)
    labels = [row[-1] for row in HOLDOUT]
    predictions = {
        "keyword": [evaluator.evaluate_case(c)["passed"] for c in cases],
        "exact": [_keyword_key(_normalize_whitespace(o)) ==
                  _keyword_key(_normalize_whitespace(k))
                  for _, _, o, k, _ in HOLDOUT],
        "accepted": [accepted_answer_match(o, k, ACCEPTED_ALTERNATIVES.get(p, ()))
                     for _, p, o, k, _ in HOLDOUT],
        "template": [template_match(o, k, ACCEPTED_ALTERNATIVES.get(p, ()))
                     for _, p, o, k, _ in HOLDOUT],
    }
    methods = {}
    for name, predicted in predictions.items():
        methods[name] = {
            "metrics": classification_metrics(labels, predicted),
            "disagreements": [row[0] for row, value in zip(HOLDOUT, predicted)
                              if row[-1] != value],
        }
    return {"dataset": "synthetic_holdout_v1", "sample_count": len(HOLDOUT),
            "unseen": False, "methods": methods}


if __name__ == "__main__":
    print(json.dumps(run_comparison(), ensure_ascii=False, indent=2))
