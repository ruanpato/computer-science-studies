"""The answers to 'how', 'why' and 'why not', the findings of the check, and the drawings."""

import unittest
from pathlib import Path

from expert.check import check, circles
from expert.draw import draw_base, draw_reasoning
from expert.explain import how, rules_behind, why, why_not
from expert.inference import Backward, backward, forward
from expert.language import Case, parse_base, parse_case, parse_fact

HERE = Path(__file__).resolve().parent.parent

TOASTER = parse_base("""\
goal fault
question plug: Is it plugged in? [yes, no]
question smell: What does it smell of? [bread, smoke]
question light: Is the light on? [yes, no]

rule powered
  if plug is yes
  and light is yes
  then toaster is powered

rule stuck
  if toaster is powered
  and smell is smoke
  then fault is a stuck spring
  because It never lets go of a slice.

rule both
  if toaster is powered
  and fault is a stuck spring
  then breakfast is late
""")


def case(text):
    return parse_case(text, TOASTER)


ALL_YES = "plug is yes\nlight is yes\nsmell is smoke\n"


class HowTest(unittest.TestCase):
    EXPECTED = (
        "breakfast is late: by rule both, because",
        "  toaster is powered: by rule powered, because",
        "    plug is yes: answered",
        "    light is yes: answered",
        "  fault is a stuck spring: by rule stuck, because",
        "    (It never lets go of a slice.)",
        "    toaster is powered: explained above, by rule powered",
        "    smell is smoke: answered",
    )

    def test_both_strategies_give_the_same_explanation(self):
        goal = parse_fact("breakfast is late")
        lines = how(goal, forward(TOASTER, case(ALL_YES)).memory)
        self.assertEqual(tuple(lines), self.EXPECTED)
        session = backward(TOASTER, case(ALL_YES))
        self.assertTrue(session.prove(goal))
        self.assertEqual(tuple(how(goal, session.memory)), self.EXPECTED)

    def test_an_unknown_fact_has_no_explanation(self):
        self.assertEqual(how(parse_fact("breakfast is late"), {}), ["breakfast is late: not known"])

    def test_the_rules_behind_a_conclusion(self):
        memory = forward(TOASTER, case(ALL_YES)).memory
        names = [rule.name for rule in rules_behind(parse_fact("breakfast is late"), memory)]
        self.assertEqual(names, ["both", "powered", "stuck"])


class WhyTest(unittest.TestCase):
    def setUp(self):
        self.reasoning = {}

        def ask(question, reasoning):
            self.reasoning[question.attribute] = reasoning
            return {"plug": "yes", "light": "yes", "smell": "smoke"}[question.attribute]

        Backward(TOASTER, ask=ask).prove(parse_fact("fault is a stuck spring"))

    def test_the_rule_that_needs_the_answer(self):
        self.assertEqual(
            why(self.reasoning["light"]),
            [
                "To find out whether toaster is powered, I am trying rule powered:",
                "  if plug is yes (known already)",
                "  and light is yes (what I am asking about)",
                "  then toaster is powered",
            ],
        )

    def test_asking_again_goes_up_to_the_goal(self):
        reasoning = self.reasoning["light"]
        self.assertEqual(
            why(reasoning, 1),
            [
                "To find out whether fault is a stuck spring, I am trying rule stuck:",
                "  if toaster is powered (what I am trying to establish)",
                "  and smell is smoke (to be checked later)",
                "  then fault is a stuck spring",
                "  (It never lets go of a slice.)",
            ],
        )
        goal = ["That is the goal: to find out whether fault is a stuck spring."]
        self.assertEqual(why(reasoning, 2), goal)
        self.assertEqual(why(reasoning, 9), goal)

    def test_a_question_about_the_goal_itself(self):
        self.assertIn("about the goal itself", why(())[0])


class WhyNotTest(unittest.TestCase):
    def test_what_is_missing(self):
        facts = case("plug is yes\nlight is no\n")
        memory = forward(TOASTER, facts).memory
        self.assertEqual(
            why_not(parse_fact("fault is a stuck spring"), TOASTER, memory),
            [
                "fault is a stuck spring: not established; one rule concludes it",
                "  rule stuck: 0 of 2 conditions known",
                "    toaster is powered: not established; one rule concludes it",
                "      rule powered: 1 of 2 conditions known",
                "        light is yes: the answer was no",
                "    smell is smoke: not answered, or answered with unknown",
            ],
        )

    def test_a_known_fact(self):
        memory = forward(TOASTER, case(ALL_YES)).memory
        lines = why_not(parse_fact("toaster is powered"), TOASTER, memory)
        self.assertEqual(lines, ["toaster is powered is known; ask how."])

    def test_a_circle_is_mentioned_once(self):
        base = parse_base("rule r\n if a is b\n then c is d\nrule s\n if c is d\n then a is b\n")
        lines = why_not(parse_fact("a is b"), base, {})
        self.assertEqual(lines[-1].strip(), "a is b: see above")


class CheckTest(unittest.TestCase):
    def findings(self, text):
        return [(f.line, f.text, f.serious) for f in check(parse_base(text))]

    def test_the_samples_have_no_serious_finding(self):
        for path in sorted((HERE / "knowledge").glob("*.rules")):
            base = parse_base(path.read_text(encoding="utf-8"))
            self.assertFalse([f for f in check(base) if f.serious], path.name)

    def test_a_rule_that_never_fires_and_the_rules_after_it(self):
        text = "rule r\n if a is b\n then c is d\nrule s\n if c is d\n then e is f\n"
        self.assertEqual(
            self.findings(text),
            [
                (1, "rule r never fires: nothing gives, asks or concludes 'a is b'", True),
                (4, "rule s never fires: 'c is d' needs rules that never fire either", True),
            ],
        )

    def test_one_question_cannot_have_two_answers(self):
        text = "question a: A? [x, y]\nrule r\n if a is x\n and a is y\n then c is d\n"
        self.assertIn("one question cannot have the answers 'x' and 'y'", self.findings(text)[0][1])

    def test_repetition(self):
        start = "question a: A? [x]\nquestion b: B? [x]\nrule r\n if a is x\n then c is d\n"
        cases = {
            "rule s\n if a is x\n then c is d\n": "rule s says the same as rule r on line 3",
            "rule s\n if b is x\n and a is x\n then c is d\n": "rule s adds nothing: rule r concludes",
            "rule s\n if c is d\n then c is d\n": "rule s concludes one of its own conditions",
        }
        for text, message in cases.items():
            with self.subTest(text=text):
                self.assertTrue(any(message in found[1] for found in self.findings(start + text)))

    def test_a_question_nobody_uses(self):
        self.assertIn("no rule uses the answer", self.findings("question a: A? [x]\n")[0][1])

    def test_circles(self):
        base = parse_base((HERE / "knowledge" / "gossip.rules").read_text(encoding="utf-8"))
        groups = [[rule.name for rule in group] for group in circles(base)]
        self.assertEqual(groups, [["clodoaldo-from-neide", "neide-from-clodoaldo"]])
        self.assertEqual(circles(TOASTER), [])


class DrawTest(unittest.TestCase):
    def test_the_whole_base(self):
        text = draw_base(TOASTER, "mermaid")
        self.assertTrue(text.startswith("flowchart LR\n"))
        self.assertIn('(["plug is yes"])', text)  # it can be asked
        self.assertIn('["toaster is powered"]', text)
        self.assertIn('{{"powered"}}', text)
        self.assertEqual(text.count("-->"), 6 + 3)  # one arrow per condition and per conclusion

    def test_only_the_reasoning_of_one_conclusion(self):
        memory = forward(TOASTER, case(ALL_YES)).memory
        text = draw_reasoning(parse_fact("toaster is powered"), memory, "dot")
        self.assertEqual(
            text.splitlines(),
            [
                "digraph reasoning {",
                "    rankdir=LR;",
                '    f1 [label="toaster is powered", shape=box];',
                '    r1 [label="powered", shape=hexagon];',
                '    f2 [label="plug is yes", shape=ellipse];',
                '    f3 [label="light is yes", shape=ellipse];',
                "    f2 -> r1;",
                "    f3 -> r1;",
                "    r1 -> f1;",
                "}",
            ],
        )

    def test_a_case_without_conclusions(self):
        self.assertEqual(forward(TOASTER, Case(())).memory, {})


if __name__ == "__main__":
    unittest.main()
