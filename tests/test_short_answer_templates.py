import unittest
from src.short_answer_templates import template_match


class ShortAnswerTemplateTests(unittest.TestCase):
    def test_affirmative_wrappers(self):
        for output, reference in (
            ("The answer is copper.", "copper"),
            ("It is called quartz", "quartz"),
            ("الإجابة هي النحاس", "النحاس"),
            ("يسمى الملح", "الملح"),
        ):
            with self.subTest(output=output):
                self.assertTrue(template_match(output, reference))

    def test_reject_negation_and_extra_claims(self):
        for output, reference in (
            ("The answer is not copper", "copper"),
            ("It is called quartz but that is false", "quartz"),
            ("الإجابة هي ليست النحاس", "النحاس"),
            ("يسمى الملح أو السكر", "الملح"),
            ("", "copper"),
        ):
            with self.subTest(output=output):
                self.assertFalse(template_match(output, reference))

    def test_explicit_alternatives(self):
        self.assertTrue(template_match("The answer is automobile", "car", ("automobile",)))
        self.assertFalse(template_match("The answer is automobile", "car"))
