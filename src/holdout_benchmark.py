"""Separate synthetic challenge set; never tune on it and report it as unseen.
Run: python -m src.holdout_benchmark
"""
import json
from src.benchmark import (
    ACCEPTED_ALTERNATIVES, EXAMPLES, accepted_answer_match,
    classification_metrics,
)

# New questions, with positive and negative answers in each language.
HOLDOUT = (
    ("en-h1", "What is the capital of Italy?", "Rome", "Rome", True),
    ("en-h2", "What is the capital of Italy?", "Rome is not the capital", "Rome", False),
    ("en-h3", "What is frozen water called?", "It is called ice", "ice", True),
    ("en-h4", "What is frozen water called?", "Steam", "ice", False),
    ("ar-h1", "ما عاصمة مصر؟", "القاهرة", "القاهرة", True),
    ("ar-h2", "ما عاصمة مصر؟", "القاهرة ليست العاصمة", "القاهرة", False),
    ("ar-h3", "ما اسم الماء المتجمد؟", "يسمى الجليد", "الجليد", True),
    ("ar-h4", "ما اسم الماء المتجمد؟", "البخار", "الجليد", False),
)


def run_holdout():
    development_prompts = {row[1] for row in EXAMPLES} | set(ACCEPTED_ALTERNATIVES)
    if development_prompts.intersection(row[1] for row in HOLDOUT):
        raise ValueError("Holdout prompts overlap development prompts.")
    labels = [row[-1] for row in HOLDOUT]
    predictions = [
        accepted_answer_match(output, reference, ACCEPTED_ALTERNATIVES.get(prompt, ()))
        for _, prompt, output, reference, _ in HOLDOUT
    ]
    return {
        "dataset": "synthetic_holdout_v1",
        "sample_count": len(HOLDOUT),
        "metrics": classification_metrics(labels, predictions),
        "disagreements": [
            row[0] for row, prediction in zip(HOLDOUT, predictions)
            if row[-1] != prediction
        ],
    }


if __name__ == "__main__":
    print(json.dumps(run_holdout(), ensure_ascii=False, indent=2))
