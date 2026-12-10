"""Offline model-output provider for reproducible evaluation experiments."""
from collections.abc import Mapping
from typing import Protocol


class OutputProvider(Protocol):
    def generate(self, prompt: str) -> str:
        """Return a model output for the given prompt."""
        ...


class MockProvider:
    """Return explicit fixtures; never call a network or invent responses."""

    def __init__(self, responses: Mapping[str, str]):
        self._responses = dict(responses)
        if not all(isinstance(k, str) and isinstance(v, str)
                   for k, v in self._responses.items()):
            raise TypeError("Mock prompts and responses must be strings.")

    def generate(self, prompt: str) -> str:
        if prompt not in self._responses:
            raise ValueError("No mock response configured for this prompt.")
        return self._responses[prompt]


def generate_cases(cases: list[dict], provider: OutputProvider) -> list[dict]:
    """Copy cases and replace outputs without modifying the source dataset."""
    return [dict(case, model_output=provider.generate(case["prompt"]))
            for case in cases]
