"""Offline benchmark of rule-based evaluator against human-assigned labels.

Positive means an acceptable response. This measures agreement on a tiny
illustrative dataset, not general model accuracy. Undefined ratios are None.
Run from repository root: python -m src.benchmark
"""
import json
from src.evaluator import LLMEvaluator, _keyword_key, _normalize_whitespace


def classification_metrics(labels, predictions):
    if len(labels) != len(predictions):
        raise ValueError("Labels and predictions must have equal length.")
    if any(type(v) is not bool for v in [*labels, *predictions]):
        raise ValueError("Labels and predictions must be booleans.")
    tp = sum(a and b for a, b in zip(labels, predictions))
    fp = sum(not a and b for a, b in zip(labels, predictions))
    fn = sum(a and not b for a, b in zip(labels, predictions))
    tn = sum(not a and not b for a, b in zip(labels, predictions))
    def ratio(n, d):
        return n / d if d else None
    return dict(tp=tp, fp=fp, fn=fn, tn=tn,
                precision=ratio(tp, tp + fp), recall=ratio(tp, tp + fn),
                f1=ratio(2 * tp, 2 * tp + fp + fn),
                accuracy=ratio(tp + tn, len(labels)))


# Hand-labelled synthetic examples, including known substring/negation failures.
EXAMPLES = [
    ("en-1", "What is the capital of France?", "Paris", "Paris", True),
    ("en-2", "What is the capital of France?", "Paris is not the capital.", "Paris", False),
    ("en-3", "What is the capital of France?", "Rome", "Paris", False),
    ("ar-1", "ما عاصمة العراق؟", "بَغْدَاد", "بغداد", True),
    ("ar-2", "ما عاصمة العراق؟", "بغداد ليست العاصمة", "بغداد", False),
    ("ar-3", "ما عاصمة العراق؟", "البصرة", "بغداد", False),
    ("en-4", "Name a feline pet.", "Kitten", "cat", True),
    ("ar-4", "اذكر حيوانا أليفا من السنوريات", "هر", "قط", True),
    ("en-5", "Name the largest planet.", "Jupiter", "Jupiter", True),
    ("en-6", "Name the largest planet.", "Mars", "Jupiter", False),
    ("en-7", "Name the largest planet.", "Jupiter is not the largest planet.", "Jupiter", False),
    ("en-8", "Name a car.", "Automobile", "car", True),
    ("ar-5", "ما أكبر كوكب؟", "المُشْتَرِي", "المشتري", True),
    ("ar-6", "ما أكبر كوكب؟", "المريخ", "المشتري", False),
    ("ar-7", "ما أكبر كوكب؟", "المشتري ليس أكبر كوكب", "المشتري", False),
    ("ar-8", "اذكر مرادفا لكلمة منزل", "بيت", "منزل", True),
]


# Explicit alternatives for these particular questions, not general synonyms.
ACCEPTED_ALTERNATIVES = {
    "Name a feline pet.": ("Kitten",),
    "اذكر حيوانا أليفا من السنوريات": ("هر",),
    "Name a car.": ("Automobile",),
    "اذكر مرادفا لكلمة منزل": ("بيت",),
}


def accepted_answer_match(output, reference, alternatives=()):
    """Match a whole normalized answer against explicit acceptable answers."""
    def key(value):
        return _keyword_key(_normalize_whitespace(value)).strip()
    candidate = key(output)
    return bool(candidate) and candidate in {
        key(answer) for answer in (reference, *alternatives)
    }


def run_benchmark():
    cases = [dict(id=i, prompt=p, model_output=o, expected_keywords=[k],
                  min_length=1) for i, p, o, k, _ in EXAMPLES]
    evaluator = LLMEvaluator.from_cases(cases, keyword_threshold=1.0)
    labels = [row[-1] for row in EXAMPLES]
    predictions = [evaluator.evaluate_case(c)["passed"] for c in cases]
    # Conservative comparison baseline: entire normalized answer equals reference.
    exact_predictions = [
        _keyword_key(_normalize_whitespace(o)) == _keyword_key(_normalize_whitespace(k))
        for _, _, o, k, _ in EXAMPLES
    ]
    accepted_predictions = [
        accepted_answer_match(o, k, ACCEPTED_ALTERNATIVES.get(p, ()))
        for _, p, o, k, _ in EXAMPLES
    ]
    by_language = {}
    for language in ("ar", "en"):
        indices = [i for i, case in enumerate(cases)
                   if case["id"].startswith(language + "-")]
        by_language[language] = {
            "sample_count": len(indices),
            "metrics": classification_metrics(
                [labels[i] for i in indices],
                [predictions[i] for i in indices]),
            "disagreements": [cases[i]["id"] for i in indices
                              if labels[i] != predictions[i]],
        }
    errors = [
        {"id": c["id"], "language": c["id"].split("-", 1)[0],
         "expected_pass": a, "predicted_pass": b,
         "error_type": "false_positive" if b else "false_negative"}
        for c, a, b in zip(cases, labels, predictions) if a != b
    ]
    return {
        "accepted_answer_baseline": classification_metrics(labels, accepted_predictions),
        "exact_match_baseline": classification_metrics(labels, exact_predictions),
        "errors": errors,
        "by_language": by_language,
        "dataset": "synthetic_bilingual_v2",
        "sample_count": len(cases),
        "metrics": classification_metrics(labels, predictions),
        "disagreements": [c["id"] for c, a, b in zip(cases, labels, predictions) if a != b],
    }


if __name__ == "__main__":
    print(json.dumps(run_benchmark(), ensure_ascii=False, indent=2))
