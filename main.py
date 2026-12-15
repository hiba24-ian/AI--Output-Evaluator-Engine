"""Command-line entry point for the AI Output Evaluator."""

import argparse
import json
import os
import sqlite3
from pathlib import Path

from src.chat_api import ChatAPIProvider
from src.evaluator import LLMEvaluator
from src.history import save_run
from src.providers import MockProvider, generate_cases
from src.reporting import write_markdown_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Evaluate model outputs against simple, explicit quality checks."
    )
    parser.add_argument(
        "--input", default="data/test_cases.json",
        help="Path to the JSON file containing test cases.",
    )
    parser.add_argument(
        "--output", default="reports/evaluation_results.json",
        help="Path where the JSON evaluation report will be written.",
    )
    parser.add_argument(
        "--threshold", type=float, default=0.8,
        help="Minimum keyword coverage required to pass (0.0 to 1.0).",
    )
    parser.add_argument("--history-db", type=Path, help="Optional local SQLite run history file.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--mock-responses", type=Path,
        help="Optional JSON object mapping prompts to offline response fixtures.",
    )
    mode.add_argument(
        "--live-api", action="store_true",
        help="Explicitly opt in to external requests (may incur charges).",
    )
    return parser


def live_provider():
    names = ("LLM_API_ENDPOINT", "LLM_MODEL", "LLM_API_KEY")
    values = [os.environ.get(name, "") for name in names]
    if not all(value.strip() for value in values):
        raise ValueError("Live mode requires LLM_API_ENDPOINT, LLM_MODEL and LLM_API_KEY.")
    return ChatAPIProvider(*values)


def main() -> int:
    args = build_parser().parse_args()
    try:
        evaluator = LLMEvaluator(args.input, keyword_threshold=args.threshold)
        if args.mock_responses is not None:
            with args.mock_responses.open(encoding="utf-8") as handle:
                responses = json.load(handle)
            if not isinstance(responses, dict):
                raise ValueError("Mock responses must be a JSON object.")
            evaluator.test_cases = generate_cases(
                evaluator.test_cases, MockProvider(responses)
            )
        elif args.live_api:
            evaluator.test_cases = generate_cases(
                evaluator.test_cases, live_provider()
            )
        summary = evaluator.run_evaluations(args.output)
        markdown_path = Path(args.output).with_suffix(".md")
        write_markdown_report(summary, markdown_path)
        if args.history_db is not None:
            mode = "live" if args.live_api else "mock" if args.mock_responses is not None else "stored"
            save_run(args.history_db, summary, mode)
    except (OSError, ValueError, TypeError, sqlite3.Error) as exc:
        print(f"Evaluation could not be completed: {exc}")
        return 1

    print("AI Output Evaluation Engine")
    print(f"Total tests: {summary['total_tests']}")
    print(f"Passed: {summary['passed_tests']}")
    print(f"Failed: {summary['failed_tests']}")
    print(f"Pass rate: {summary['pass_rate']:.1%}")
    print(f"JSON report saved to: {Path(args.output)}")
    print(f"Readable Markdown report saved to: {markdown_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
