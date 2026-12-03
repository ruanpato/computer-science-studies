"""The text format: what it reads, and the line and the advice of each mistake."""

import unittest
from fractions import Fraction

from fuzzy.language import LanguageError, parse_controller
from fuzzy.model import And, Is, Or

GOOD = """\
title A title
input heat in °C from -10 to 40   # a comment
  low is triangle -10 -10 20
  High is trapezoid 10 20.5 40 40
input noise from 0 to 1
  loud is triangle 0 1 1
output speed in % from 0 to 100
  slow is triangle 0 0 60
  fast is triangle 40 100 100
  otherwise 50
rule if heat is high and noise is not loud or heat is low then speed is fast
"""


class Reading(unittest.TestCase):
    def test_a_controller(self):
        c = parse_controller(GOOD)
        self.assertEqual(c.title, "A title")
        self.assertEqual([v.name for v in c.inputs], ["heat", "noise"])
        self.assertEqual((c.inputs[0].unit, c.inputs[1].unit, c.output.unit), ("°C", "", "%"))
        self.assertEqual((c.inputs[0].low, c.inputs[0].high), (-10, 40))
        self.assertEqual(c.inputs[0].by_name["high"].corners, (10, Fraction("20.5"), 40, 40))
        self.assertEqual(c.inputs[0].by_name["low"].corners, (-10, -10, -10, 20))
        self.assertEqual(c.otherwise, 50)

    def test_and_binds_more_tightly_than_or(self):
        (rule,) = parse_controller(GOOD).rules
        both = And((Is("heat", "high"), Is("noise", "loud", negated=True)))
        self.assertEqual(rule.condition, Or((both, Is("heat", "low"))))
        self.assertEqual(str(rule.condition), "heat is high and noise is not loud or heat is low")

    def test_rules_may_come_first(self):
        lines = GOOD.splitlines()
        moved = "\n".join([lines[-1], *lines[:-1]])
        self.assertEqual(
            parse_controller(moved).rules[0].condition, parse_controller(GOOD).rules[0].condition
        )


class Mistakes(unittest.TestCase):
    CASES = (
        (
            "input noise from 0 to 1",
            "input heat from 0 to 1",
            5,
            "already a variable 'heat' on line 2",
        ),
        ("input noise from 0 to 1", "input noise from 1 to 1", 5, "the universe is empty"),
        ("input noise from 0 to 1", "input noise 0 to 1", 5, "write it as 'input name in unit"),
        ("input noise from 0 to 1", "input noise from 0 to one", 5, "'one' is not a number"),
        ("input noise from 0 to 1", "input then from 0 to 1", 5, "'then' cannot be a name"),
        ("input noise from 0 to 1", "output noise from 0 to 1", 7, "already an output on line 5"),
        ("loud is triangle 0 1 1", "loud is triangle 0 1", 6, "takes 3 numbers"),
        ("loud is triangle 0 1 1", "loud is gaussian 0 1", 6, "'gaussian' is not a shape"),
        ("loud is triangle 0 1 1", "loud is triangle 0 1 0.5", 6, "in increasing order"),
        ("loud is triangle 0 1 1", "loud is triangle 1 1 1", 6, "has no width"),
        ("loud is triangle 0 1 1", "loud is triangle 0 1 2", 6, "outside the universe of noise"),
        ("loud is triangle 0 1 1", "", 5, "noise has no sets"),
        ("slow is triangle 0 0 60", "fast is triangle 0 0 60", 9, "already has a set 'fast'"),
        ("otherwise 50", "otherwise 500", 10, "500 is outside the universe of speed"),
        ("otherwise 50", "otherwise 50\notherwise 5", 11, "already an 'otherwise' on line 10"),
        ("otherwise 50", "maybe 50", 10, "'maybe' does not start a statement"),
        ("title A title", "low is triangle 0 1 1", 1, "a set comes after the 'input'"),
        ("title A title", "otherwise 1", 1, "'otherwise' comes after the 'output'"),
        ("heat is high and", "cold is high and", 11, "no input 'cold'; there is: heat, noise"),
        ("heat is high and", "heat is mild and", 11, "heat has no set 'mild'; it has: low, high"),
        ("heat is high and", "speed is fast and", 11, "'speed' is an output, and after 'if'"),
        ("heat is high and", "heat high and", 11, "'heat high' is not a condition"),
        ("heat is high and", "and", 11, "'nothing' is not a condition"),
        ("then speed is fast", "then heat is low", 11, "'heat' is an input, and after 'then'"),
        ("then speed is fast", "then speed is not fast", 11, "without 'not'"),
        ("then speed is fast", "so speed is fast", 11, "write a rule as"),
        ("rule if", "rule when", 11, "write a rule as"),
    )

    def test_each_mistake_has_its_line_and_its_advice(self):
        for old, new, line, text in self.CASES:
            with self.subTest(new or f"without {old}"):
                self.assertIn(old, GOOD)
                with self.assertRaises(LanguageError) as caught:
                    parse_controller(GOOD.replace(old, new, 1))
                mistakes = caught.exception.mistakes
                self.assertEqual([m.line for m in mistakes], [line], mistakes)
                self.assertIn(text, mistakes[0].text)

    def test_all_the_mistakes_at_once_and_none_that_follows_from_another(self):
        bad = GOOD.replace("from -10 to 40", "from -10").replace("otherwise 50", "otherwise x")
        with self.assertRaises(LanguageError) as caught:
            parse_controller(bad)
        self.assertEqual([m.line for m in caught.exception.mistakes], [2, 10])

    def test_a_broken_set_is_reported_once_and_not_in_its_rules(self):
        with self.assertRaises(LanguageError) as caught:
            parse_controller(GOOD.replace("low is triangle -10 -10 20", "low is triangle -10 20"))
        self.assertEqual([m.line for m in caught.exception.mistakes], [3])

    def test_parts_that_are_missing(self):
        for text, missing in (
            ("", "'input'"),
            ("input x from 0 to 1\n a is triangle 0 0 1\n", "'output'"),
            ("output x from 0 to 1\n a is triangle 0 0 1\n", "'rule'"),
        ):
            with self.subTest(missing), self.assertRaises(LanguageError) as caught:
                parse_controller(text)
            self.assertIn(missing, str(caught.exception))


if __name__ == "__main__":
    unittest.main()
