"""The text format: what it reads, and the line and the advice of every mistake."""

import unittest

from expert.language import (
    Case,
    Fact,
    LanguageError,
    Question,
    Rule,
    parse_base,
    parse_case,
    parse_fact,
)

BASE = """\
# A comment.
title The Toaster
goal fault
question smell: What does it smell of? [bread, smoke]   # another comment
fact toaster is old

rule burnt
  if smell is smoke
  and toaster is old
  then fault is the timer
  and bread is charcoal
  because The timer counts
  because in dog years.
"""


class ReadingTest(unittest.TestCase):
    def test_every_statement(self):
        base = parse_base(BASE)
        self.assertEqual((base.title, base.goal), ("The Toaster", "fault"))
        question = Question("smell", "What does it smell of?", ("bread", "smoke"), 4)
        self.assertEqual(base.questions, (question,))
        self.assertEqual(base.facts, (Fact("toaster", "old"),))
        rule = Rule(
            "burnt",
            (Fact("smell", "smoke"), Fact("toaster", "old")),
            (Fact("fault", "the timer"), Fact("bread", "charcoal")),
            "The timer counts in dog years.",
            7,
        )
        self.assertEqual(base.rules, (rule,))

    def test_case_and_spaces_do_not_matter(self):
        self.assertEqual(parse_fact("  Amplifier   LIGHT is Red "), Fact("amplifier light", "red"))
        self.assertEqual(parse_base(BASE.upper().replace("RULE BURNT", "rule burnt")).goal, "fault")

    def test_accents_hyphens_and_apostrophes(self):
        self.assertEqual(
            parse_fact("creature is the neighbour's Boitatá"),
            Fact("creature", "the neighbour's boitatá"),
        )

    def test_an_empty_text_is_an_empty_base(self):
        self.assertEqual(parse_base("# nothing\n\n").rules, ())


class MistakesTest(unittest.TestCase):
    def mistakes(self, text):
        with self.assertRaises(LanguageError) as caught:
            parse_base(text)
        return [(m.line, m.text) for m in caught.exception.mistakes]

    def test_each_mistake_has_its_line_and_says_what_to_write(self):
        rule = "rule r\n if a is b\n then c is d\n"
        cases = [
            ("when a is b\n", 1, "'when' does not start a statement; use title, goal"),
            ("\nif a is b\n", 2, "'if' is outside a rule"),
            ("rule r\n if a = b\n then c is d\n", 2, "write it as 'attribute is value'"),
            ("rule r\n if a is b!\n then c is d\n", 2, "'b!' is not a name"),
            ("rule Big Rule\n if a is b\n then c is d\n", 1, "a rule needs a name"),
            (rule + "\n" + rule, 5, "there is already a rule 'r' on line 1"),
            ("rule r\n then c is d\n", 2, "'then' comes once, after 'if'"),
            ("rule r\n and c is d\n", 2, "'and' comes after 'if' or 'then'"),
            ("rule r\n if a is b\n\nfact c is d\n", 1, "the rule 'r' has no 'then'"),
            ("rule r\n\nfact c is d\n", 1, "the rule 'r' has no 'if'"),
            ("rule r\n if a is b\n if c is d\n then e is f\n", 3, "a rule has one 'if'"),
            ("rule r\n if a is b\n and a is b\n then c is d\n", 3, "says 'a is b' twice"),
            ("rule r\n if a is b\n because x\n then c is d\n", 3, "'because' comes after 'then'"),
            ("rule r\n if a is unknown\n then c is d\n", 2, "'unknown' is an answer"),
            ("question a What? [b, c]\n", 1, "write a question as"),
            ("question a: What? [b, b]\n", 1, "the same value twice"),
            ("question a: What? [b, unknown]\n", 1, "already takes the answer 'unknown'"),
            (
                "question a: What? [b]\nquestion a: Who? [c]\n",
                2,
                "already a question about 'a' on line 1",
            ),
            ("question a: What? [b, ]\n", 1, "'' is not a name"),
            ("fact a is b\nfact a is b\n", 2, "the fact 'a is b' is already given"),
            (rule + "goal c\ngoal a\n", 5, "there is already a goal on line 4"),
            (rule + "goal z\n", 4, "nothing in the base says anything about the goal 'z'"),
            (
                "question a: What? [x, y]\n" + rule,
                3,
                "'b' is not an answer to the question about 'a', which takes: x, y",
            ),
        ]
        for text, line, message in cases:
            with self.subTest(text=text):
                found = self.mistakes(text)
                self.assertTrue(any(at == line and message in what for at, what in found), found)

    def test_all_the_mistakes_come_together(self):
        text = "fact a\nrule r\n if b is c\nrule s\n then d is e\nhello\n"
        self.assertEqual([line for line, _ in self.mistakes(text)], [1, 2, 5, 6])


class CaseTest(unittest.TestCase):
    def setUp(self):
        self.base = parse_base(BASE)

    def test_facts_and_expectations(self):
        case = parse_case("# night\nsmell is smoke\nexpect fault is the timer\n", self.base)
        self.assertEqual(case, Case((Fact("smell", "smoke"),), (Fact("fault", "the timer"),)))
        self.assertEqual(case.answer("smell"), "smoke")
        self.assertIsNone(case.answer("fault"))

    def test_unknown_is_the_same_as_not_answered(self):
        self.assertEqual(parse_case("smell is unknown\n", self.base), Case(()))

    def test_mistakes(self):
        cases = {
            "colour is red\n": "line 1: the base says nothing about 'colour'",
            "\nsmell is roses\n": "line 2: 'roses' is not an answer",
            "toaster is new\n": "line 1: the base never says 'toaster is new'; it knows toaster: old",
            "smell is smoke\nsmell is bread\n": "line 2: the case already says something about 'smell'",
            "smoke\nexpect smoke\n": "line 1: 'smoke' is not a fact.*line 2: 'smoke' is not a fact",
        }
        for text, message in cases.items():
            with self.subTest(text=text), self.assertRaisesRegex(LanguageError, message):
                parse_case(text, self.base)


if __name__ == "__main__":
    unittest.main()
