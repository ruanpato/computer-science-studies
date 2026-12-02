"""Both strategies: worked by hand, on every case of the samples, and against each other on random bases."""

import random
import unittest
from pathlib import Path

from expert.inference import Backward, Reason, backward, forward, goals_of, initial_memory, unmet
from expert.language import (
    Case,
    Fact,
    KnowledgeBase,
    Question,
    Rule,
    parse_base,
    parse_case,
    parse_fact,
)

HERE = Path(__file__).resolve().parent.parent
SAMPLES = {
    path.stem: parse_base(path.read_text(encoding="utf-8"))
    for path in sorted((HERE / "knowledge").glob("*.rules"))
}


def cases_of(name):
    for path in sorted((HERE / "cases" / name).glob("*.case")):
        yield path.stem, parse_case(path.read_text(encoding="utf-8"), SAMPLES[name])


def facts(*texts):
    return {parse_fact(text) for text in texts}


def base_of(text):
    """A base from one line per rule, as in 'a b > c'. A condition that no rule concludes is a question."""
    rules = []
    for i, line in enumerate(text.split(";")):
        conditions, conclusions = line.split(">")
        rules.append(
            Rule(
                f"r{i + 1}",
                tuple(Fact(name, "yes") for name in conditions.split()),
                tuple(Fact(name, "yes") for name in conclusions.split()),
            )
        )
    concluded = {fact.attribute for rule in rules for fact in rule.conclusions}
    asked = {fact.attribute for rule in rules for fact in rule.conditions} - concluded
    questions = tuple(Question(name, f"{name}?", ("yes", "no")) for name in sorted(asked))
    return KnowledgeBase(tuple(rules), questions=questions)


def yes(*names):
    return Case(tuple(Fact(name, "yes") for name in names))


class ForwardTest(unittest.TestCase):
    def test_by_hand(self):
        result = forward(base_of("b > c; a > b; c x > d"), yes("a"))
        self.assertEqual([(f.number, f.rule.name) for f in result.firings], [(1, "r2"), (2, "r1")])
        self.assertEqual({fact.attribute for fact in result.memory}, {"a", "b", "c"})
        # Pass 1 checks b, a, c. Pass 2 checks b, c, x. Pass 3 checks c, x and fires nothing.
        self.assertEqual((result.passes, result.conditions_checked), (3, 8))

    def test_each_rule_fires_once_in_a_circle(self):
        result = forward(base_of("a > b; b > a; x > a"), yes("x"))
        self.assertEqual(len(result.firings), 3)

    def test_a_rule_whose_conclusions_are_known_fires_without_news(self):
        result = forward(base_of("a > c; b > c"), yes("a", "b"))
        self.assertEqual([len(f.new) for f in result.firings], [1, 0])
        self.assertEqual(result.memory[Fact("c", "yes")].source.name, "r1")

    def test_several_conclusions(self):
        self.assertIn(Fact("c", "yes"), forward(base_of("a > b c"), yes("a")).memory)

    def test_the_result_does_not_depend_on_the_order_of_the_rules(self):
        rng = random.Random(7)
        base = SAMPLES["pamonha-car"]
        for _, case in cases_of("pamonha-car"):
            expected = set(forward(base, case).memory)
            for _ in range(10):
                rules = rng.sample(base.rules, len(base.rules))
                shuffled = KnowledgeBase(tuple(rules), base.facts, base.questions)
                self.assertEqual(set(forward(shuffled, case).memory), expected)


class BackwardTest(unittest.TestCase):
    def test_asks_only_what_the_goal_needs(self):
        base = base_of("a > b; b c > d; z > y")
        session = backward(base, yes("a", "c", "z"))
        self.assertTrue(session.prove(Fact("d", "yes")))
        self.assertEqual(list(session.asked), ["a", "c"])

    def test_stops_at_the_first_condition_that_fails(self):
        session = backward(base_of("a b c > d"), yes("b", "c"))
        self.assertFalse(session.prove(Fact("d", "yes")))
        self.assertEqual(list(session.asked), ["a"])

    def test_a_question_is_asked_once_whatever_the_answer(self):
        base = base_of("a > b; a > c; a > d")
        for answer in ("yes", "no", None):
            asked = []

            def ask(question, reasoning, answer=answer, asked=asked):
                asked.append(question.attribute)
                return answer

            session = Backward(base, ask=ask)
            for goal in "bcd":
                self.assertEqual(session.prove(Fact(goal, "yes")), answer == "yes")
            self.assertEqual(asked, ["a"])

    def test_a_goal_that_can_be_asked_is_asked_when_no_rule_proves_it(self):
        rule = Rule("r", (Fact("x", "yes"),), (Fact("a", "yes"),))
        question = Question("a", "a?", ("yes", "no"))
        base = KnowledgeBase((rule,), questions=(question,))
        self.assertTrue(Backward(base, ask=lambda q, r: "yes").prove(Fact("a", "yes")))

    def test_an_answer_may_settle_the_goal_whose_rule_is_being_tried(self):
        # To prove 'a is no' the rule needs 'a is yes', which asks about a; the answer is 'no'.
        rule = Rule("r", (Fact("a", "yes"),), (Fact("a", "no"),))
        base = KnowledgeBase((rule,), questions=(Question("a", "a?", ("yes", "no")),))
        session = backward(base, Case((Fact("a", "no"),)))
        self.assertTrue(session.prove(Fact("a", "no")))
        self.assertEqual(session.memory[Fact("a", "no")], Reason("answered"))

    def test_a_pure_circle_proves_nothing(self):
        session = Backward(base_of("a > b; b > c; c > a"))
        self.assertFalse(session.prove(Fact("a", "yes")))
        self.assertEqual(session.memory, {})

    def test_a_failure_found_inside_a_circle_is_tried_again(self):
        # n fails while c is being proved, because its only rule needs c. Then x proves c, and n follows.
        base = base_of("n > c; c > n; x > c; c n > g")
        session = backward(base, yes("x"))
        self.assertTrue(session.prove(Fact("g", "yes")))
        self.assertEqual([e.kind for e in session.events].count("again"), 1)
        self.assertEqual(list(session.asked), ["x"])

    def test_a_large_circle_takes_few_steps(self):
        # 40 goals where each follows from any other: without remembering failures this would take 39! paths.
        names = [f"n{i}" for i in range(40)]
        text = ";".join(f"{a} > {b}" for a in names for b in names if a != b)
        session = Backward(base_of(text))
        self.assertFalse(session.prove(Fact("n0", "yes")))
        self.assertEqual(session.rules_tried, 40 * 39)

    def test_find_gives_the_first_value_or_all_of_them(self):
        base = SAMPLES["pamonha-car"]
        case = dict(cases_of("pamonha-car"))["two-faults"]
        first = backward(base, case)
        self.assertEqual(first.find("fault"), [Fact("fault", "wet spark plugs")])
        every = backward(base, case)
        self.assertEqual(
            every.find("fault", every=True),
            [Fact("fault", "wet spark plugs"), Fact("fault", "a blown fuse")],
        )
        self.assertLess(len(first.asked), len(every.asked))


class SamplesTest(unittest.TestCase):
    def test_every_case_gives_what_it_expects(self):
        count = 0
        for name, base in SAMPLES.items():
            for case_name, case in cases_of(name):
                with self.subTest(base=name, case=case_name):
                    self.assertTrue(case.expected)
                    self.assertEqual(unmet(case, forward(base, case)), [])
                    count += 1
        self.assertEqual(count, 12)

    def test_all_the_facts_derived_in_one_case(self):
        case = dict(cases_of("pamonha-car"))["farofa"]
        derived = set(forward(SAMPLES["pamonha-car"], case).memory) - set(case.facts)
        self.assertEqual(
            derived,
            facts(
                "car is a Kombi",
                "battery is charged",
                "amplifier is without power",
                "fault is an unplugged cable",
                "remedy is a biscuit at the other end of the car",
                "town is eating bread",
            ),
        )

    def test_the_proof_of_one_case(self):
        case = dict(cases_of("pamonha-car"))["farofa"]
        session = backward(SAMPLES["pamonha-car"], case)
        goal = parse_fact("fault is an unplugged cable")
        self.assertTrue(session.prove(goal))
        rule = session.memory[goal].source
        self.assertEqual(rule.name, "dog-on-the-cables")
        self.assertEqual(session.memory[rule.conditions[0]].source.name, "amplifier-off")
        self.assertEqual(session.memory[rule.conditions[1]], Reason("answered"))

    def test_both_strategies_agree_on_every_goal_of_every_case(self):
        checked = 0
        for name, base in SAMPLES.items():
            for case_name, case in cases_of(name):
                known = forward(base, case).memory
                for goal in goals_of(base):
                    with self.subTest(base=name, case=case_name, goal=str(goal)):
                        self.assertEqual(backward(base, case).prove(goal), goal in known)
                        checked += 1
        self.assertGreater(checked, 400)


def closure(base, case):
    """What follows from a case, in the plainest way: the reference for the random bases."""
    known = set(initial_memory(base, case))
    while True:
        new = {
            f for r in base.rules if known.issuperset(r.conditions) for f in r.conclusions
        } - known
        if not new:
            return known
        known |= new


def random_base(rng):
    """A small base with circles, rules that never fire, several conclusions and questions about conclusions."""
    names = "abcdefgh"
    pool = [Fact(name, value) for name in names for value in ("yes", "no")]
    rules = tuple(
        Rule(
            f"r{i}",
            tuple(rng.sample(pool, rng.randint(1, 3))),
            tuple(rng.sample(pool, rng.choice((1, 1, 1, 2)))),
        )
        for i in range(rng.randint(3, 16))
    )
    asked = rng.sample(names, rng.randint(1, 4))
    questions = tuple(Question(name, f"{name}?", ("yes", "no")) for name in asked)
    given = tuple(rng.sample(pool, rng.randint(0, 2)))
    answers = tuple(Fact(name, rng.choice(("yes", "no"))) for name in asked if rng.random() < 0.8)
    return KnowledgeBase(rules, given, questions), Case(answers)


class RandomBasesTest(unittest.TestCase):
    def test_both_strategies_agree_with_the_closure(self):
        rng = random.Random(99)
        proved = again = 0
        for _ in range(1500):
            base, case = random_base(rng)
            expected = closure(base, case)
            self.assertEqual(set(forward(base, case).memory), expected)
            shared = backward(base, case)
            for goal in goals_of(base):
                alone = backward(base, case)
                self.assertEqual(alone.prove(goal), goal in expected, (base, case, goal))
                self.assertEqual(shared.prove(goal), goal in expected, (base, case, goal))
                proved += goal in expected
                again += any(event.kind == "again" for event in alone.events)
        self.assertGreater(proved, 5000)
        self.assertGreater(again, 100)  # the circles that need another pass do come up

    def test_every_reason_ends_in_what_was_given_or_answered(self):
        rng = random.Random(5)
        for _ in range(300):
            base, case = random_base(rng)
            session = backward(base, case)
            for goal in goals_of(base):
                session.prove(goal)
            for memory in (forward(base, case).memory, session.memory):
                order = {fact: i for i, fact in enumerate(memory)}
                for fact, reason in memory.items():
                    if isinstance(reason.source, Rule):
                        self.assertIn(fact, reason.source.conclusions)
                        for condition in reason.source.conditions:
                            self.assertLess(order[condition], order[fact])


if __name__ == "__main__":
    unittest.main()
