"""Optional offline matcher for short factual answers, not semantic entailment."""
import unicodedata
from src.benchmark import accepted_answer_match

PREFIXES = ("it is called ", "the answer is ", "يسمى ", "الإجابة هي ")


def normalize_surface(text):
    text = unicodedata.normalize("NFC", text).strip().casefold()
    return " ".join(text.rstrip(".!؟").split())


def template_match(output, reference, alternatives=()):
    """Accept an exact answer or one explicitly allowed affirmative wrapper."""
    candidate = normalize_surface(output)
    if accepted_answer_match(candidate, reference, alternatives):
        return True
    for prefix in PREFIXES:
        if candidate.startswith(prefix):
            return accepted_answer_match(
                candidate[len(prefix):], reference, alternatives
            )
    return False
