"""Transparent, rule-based evaluation of model outputs.

This module checks expected keyword coverage and minimum output length.
It does not assess semantic correctness or use an LLM.
"""

from __future__ import annotations

import unicodedata
from pathlib import Path
from typing import Any

from src.utils import load_json_file, save_json_file


def _normalize_whitespace(value: str) -> str:
    """Trim a string and collapse repeated whitespace to single spaces."""
    return " ".join(value.split())


def _keyword_key(value: str) -> str:
    """Normalize canonical Unicode and optional Arabic vowel marks for matching."""
    value = unicodedata.normalize("NFC", value).casefold()
    return "".join(
        char for char in value
        if char != "\u0640" and not ("\u064b" <= char <= "\u0652" or char == "\u0670")
    )


class LLMEvaluator:
    """Evaluate a JSON collection of test cases using explicit rules."""

    def __init__(self, data_path: str | Path, keyword_threshold: float = 0.8):
        self._configure_threshold(keyword_threshold)
        self.data_path = Path(data_path)
        loaded = load_json_file(self.data_path)
        if not isinstance(loaded, list):
            raise ValueError("The test-case JSON file must contain a list.")
        self.test_cases = loaded
        for index, case in enumerate(self.test_cases):
            self._validate_case(case, index)

    def _configure_threshold(self, keyword_threshold: float) -> None:
        if isinstance(keyword_threshold, bool) or not isinstance(keyword_threshold, (int, float)):
            raise TypeError("keyword_threshold must be a number (not a boolean).")
        if not 0.0 <= keyword_threshold <= 1.0:
            raise ValueError("keyword_threshold must be between 0.0 and 1.0.")
        self.keyword_threshold = float(keyword_threshold)

    @classmethod
    def from_cases(cls, cases: list[dict[str, Any]], keyword_threshold: float = 0.8) -> LLMEvaluator:
        """Construct an evaluator from in-memory cases without file I/O."""
        instance = cls.__new__(cls)
        instance._configure_threshold(keyword_threshold)
        if not isinstance(cases, list):
            raise ValueError("Cases must be a list.")
        instance.data_path = None
        instance.test_cases = cases
        for index, case in enumerate(cases):
            instance._validate_case(case, index)
        return instance

    @staticmethod
    def _validate_case(case: Any, index: int) -> None:
        if not isinstance(case, dict):
            raise ValueError(f"Test case at index {index} must be a JSON object.")
        required = ("id", "prompt", "model_output", "expected_keywords", "min_length")
        missing = [field for field in required if field not in case]
        if missing:
            raise ValueError(f"Test case at index {index} is missing: {', '.join(missing)}.")
        for field in ("id", "prompt", "model_output"):
            if not isinstance(case[field], str):
                raise ValueError(f"Test case {index}: '{field}' must be a string.")
        if not isinstance(case["expected_keywords"], list) or not all(
            isinstance(word, str) and _keyword_key(word.strip()).strip()
            for word in case["expected_keywords"]
        ):
            raise ValueError(
                f"Test case {index}: 'expected_keywords' must be a list of non-empty strings."
            )
        if isinstance(case["min_length"], bool) or not isinstance(case["min_length"], int):
            raise ValueError(f"Test case {index}: 'min_length' must be a non-negative integer.")
        if case["min_length"] < 0:
            raise ValueError(f"Test case {index}: 'min_length' cannot be negative.")

    def evaluate_case(self, case: dict[str, Any]) -> dict[str, Any]:
        """Return a deterministic evaluation result for one validated case."""
        self._validate_case(case, 0)
        normalized_output = _normalize_whitespace(case["model_output"])
        output_folded = _keyword_key(normalized_output)

        # Trim keywords and collapse repeated spaces before matching.
        unique_keywords = []
        seen_keywords = set()
        duplicate_keywords = []
        for raw_word in case["expected_keywords"]:
            word = _normalize_whitespace(raw_word)
            normalized_word = _keyword_key(word)
            if normalized_word in seen_keywords:
                duplicate_keywords.append(raw_word)
            else:
                seen_keywords.add(normalized_word)
                unique_keywords.append(word)

        found = [word for word in unique_keywords if _keyword_key(word) in output_folded]
        missing = [word for word in unique_keywords if _keyword_key(word) not in output_folded]
        score = len(found) / len(unique_keywords) if unique_keywords else 1.0
        length_passed = len(normalized_output) >= case["min_length"]
        keyword_passed = score >= self.keyword_threshold
        checks = {
            "keyword_coverage": keyword_passed,
            "minimum_length": length_passed,
        }
        return {
            "id": case["id"],
            "prompt": case["prompt"],
            "passed": all(checks.values()),
            "keyword_coverage": round(score, 3),
            "keyword_threshold": self.keyword_threshold,
            "matched_keywords": found,
            "missing_keywords": missing,
            "duplicate_expected_keywords": duplicate_keywords,
            "output_length": len(normalized_output),
            "raw_output_length": len(case["model_output"]),
            "minimum_length": case["min_length"],
            "checks": checks,
            "failure_reasons": [
                name for name, passed in checks.items() if not passed
            ],
        }

    def run_evaluations(self, output_report_path: str | Path) -> dict[str, Any]:
        """Evaluate all cases, save a JSON report, and return its contents."""
        results = [self.evaluate_case(case) for case in self.test_cases]
        total = len(results)
        passed = sum(result["passed"] for result in results)
        summary = {
            "evaluation_method": "rule_based_keyword_and_length_checks",
            "semantic_accuracy_assessed": False,
            "total_tests": total,
            "passed_tests": passed,
            "failed_tests": total - passed,
            "pass_rate": round(passed / total, 3) if total else 0.0,
            "keyword_threshold": self.keyword_threshold,
            "details": results,
        }
        save_json_file(summary, output_report_path)
        return summary
