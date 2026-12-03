"""The files are read as they are written, and every mistake is reported with its line and what to write."""

import tempfile
import unittest
from pathlib import Path

from helpers import WORLDS, world

from strips.language import LanguageError, load_problem, parse_domain, parse_plan, parse_problem
from strips.model import Fact, say

DOMAIN = """\
domain coffee: how to wake up
predicate in(x, y): {x} is in {y}
predicate empty(x)
predicate awake
action pour(x, y): pour {x} into {y}
  needs empty(y), x != y
  adds in(x, y)
  deletes empty(y)
"""
PROBLEM = """\
problem monday
domain coffee
objects coffee, mug
start empty(mug)
goal in(coffee, mug)
"""
NOT_A_FACT = "is not a fact; write it as on(a, b), or as a name alone"

# What is replaced in the text, what comes in its place, and the mistakes that are reported.
OF_A_DOMAIN = [
    (
        "domain coffee: how to wake up",
        "",
        ["1: the domain has no name; start with 'domain NAME'"],
    ),
    ("coffee:", "cof fee:", ["1: 'domain' needs a name of letters, digits and hyphens"]),
    ("predicate awake", "domain tea", ["4: the domain already has the name 'coffee'; keep one"]),
    ("predicate awake", "predicate empty(z)", ["4: the predicate 'empty' is declared twice"]),
    (
        "empty(x)",
        "empty(x, x)",
        [
            "3: the parameter 'x' of 'empty' appears twice",
            "6: empty(y) has 1 name; write it as empty(x, x)",
            "8: empty(y) has 1 name; write it as empty(x, x)",
        ],
    ),
    (
        "{x} is in {y}",
        "{x} is in {z}",
        ["2: the sentence speaks of {z}, which is not in in(x, y)"],
    ),
    ("predicate awake", "predicate awake(", [f"4: 'awake(' {NOT_A_FACT}"]),
    (
        "predicate awake",
        "predicate awake(x,)",
        ["4: nothing between two commas is not a name; use letters, digits and hyphens"],
    ),
    (
        "predicate awake",
        "fact awake",
        [
            (
                "4: a line of a domain cannot start with 'fact'; "
                "use domain, predicate, action, needs, adds or deletes"
            )
        ],
    ),
    ("predicate awake", "adds awake", ["4: 'adds' must come after an action"]),
    (
        "needs empty(y)",
        "needs full(y)",
        ["6: there is no predicate 'full'; there is: in, empty, awake"],
    ),
    (
        "needs empty(y)",
        "needs empty(z)",
        ["6: 'z' in 'empty(z)' is not a parameter of pour(x, y)"],
    ),
    ("x != y", "x != z", ["6: 'z' in 'x != z' is not a parameter of pour(x, y)"]),
    ("x != y", "x != x", ["6: 'x != x' is not a pair; write it as x != y"]),
    ("x != y", "not awake", [f"6: 'not awake' {NOT_A_FACT}"]),
    ("adds in(x, y)", "adds", ["7: 'adds' needs facts after it, separated by commas"]),
    (
        "adds in(x, y)",
        "adds in(x, y), empty(y)",
        ["5: the action 'pour' both adds and deletes empty(y)"],
    ),
    (
        "deletes empty(y)",
        "action drink(x)",
        ["8: the action 'drink' changes nothing; give it adds or deletes"],
    ),
    (
        "deletes empty(y)",
        "action pour(x)\n adds empty(x)",
        ["8: the action 'pour' is written twice"],
    ),
    ("action pour(x, y)", "action pour x, y", [f"5: 'pour x, y' {NOT_A_FACT}"]),
]
OF_A_PROBLEM = [
    ("problem monday", "", ["1: the problem has no name; start with 'problem NAME'"]),
    ("domain coffee", "", ["5: the problem does not say its domain; write 'domain NAME'"]),
    (
        "domain coffee",
        "domain",
        ["2: 'domain' needs the name of a domain, as in 'domain blocks'"],
    ),
    (
        "domain coffee",
        "domain coffee\ndomain tea",
        ["3: the problem already has the domain 'coffee'; keep one"],
    ),
    (
        "objects coffee, mug",
        "objects coffee, mug, mug",
        ["3: the object 'mug' is listed twice"],
    ),
    (
        "objects coffee, mug",
        "objects coffee",
        [
            "4: 'mug' in 'empty(mug)' is not in the line 'objects'",
            "5: 'mug' in 'in(coffee, mug)' is not in the line 'objects'",
        ],
    ),
    (
        "objects coffee, mug",
        "objects coffee; mug",
        ["3: 'coffee; mug' is not a name; use letters, digits and hyphens"],
    ),
    (
        "start empty(mug)",
        "start",
        ["4: 'start' needs facts after it, separated by commas"],
    ),
    (
        "start empty(mug)",
        "",
        ["5: the problem has no line 'start'; write 'start on(a, b)'"],
    ),
    (
        "start empty(mug)",
        "start empty(mug)\nstart empty(mug)",
        ["5: empty(mug) is written twice in 'start'"],
    ),
    (
        "goal in(coffee, mug)",
        "",
        ["4: the problem has no line 'goal'; write 'goal on(b, a)'"],
    ),
    (
        "goal in(coffee, mug)",
        "goal in(coffee)",
        ["5: in(coffee) has 1 name; write it as in(x, y)"],
    ),
    (
        "goal",
        "wish",
        [
            (
                "5: a line of a problem cannot start with 'wish'; "
                "use problem, domain, objects, start or goal"
            ),
            "5: the problem has no line 'goal'; write 'goal on(b, a)'",
        ],
    ),
]


def mistakes(read, text: str) -> list[str]:
    try:
        read(text)
    except LanguageError as error:
        return [f"{m.line}: {m.text}" for m in error.mistakes]
    return []


def problem(text: str):
    return parse_problem(text, lambda name: parse_domain(DOMAIN))


class Reading(unittest.TestCase):
    def test_a_domain_has_the_parts_that_were_written(self):
        domain = parse_domain(DOMAIN)
        self.assertEqual((domain.name, domain.title), ("coffee", "how to wake up"))
        self.assertEqual([p.name for p in domain.predicates], ["in", "empty", "awake"])
        pour = domain.action("pour")
        self.assertEqual(pour.parameters, ("x", "y"))
        self.assertEqual(pour.needs, (Fact("empty", ("y",)),))
        self.assertEqual(pour.different, (("x", "y"),))
        self.assertEqual(pour.adds, (Fact("in", ("x", "y")),))
        self.assertEqual(pour.deletes, (Fact("empty", ("y",)),))
        self.assertEqual(say(pour, ("coffee", "mug")), "pour coffee into mug")
        self.assertEqual(say(domain.predicates[1], ("mug",)), "empty(mug)")

    def test_case_spaces_comments_and_order_do_not_matter(self):
        lines = DOMAIN.splitlines()
        shuffled = "\n".join([*lines[4:], *lines[:4]]).upper().replace(", ", "  ,") + "\n# the end"
        one, two = parse_domain(DOMAIN), parse_domain(shuffled)
        self.assertEqual(one.predicates[0].parameters, two.predicates[0].parameters)
        self.assertEqual(
            [(a.name, a.needs, a.adds, a.deletes, a.different) for a in one.actions],
            [(a.name, a.needs, a.adds, a.deletes, a.different) for a in two.actions],
        )

    def test_a_list_can_go_on_in_another_line(self):
        text = DOMAIN.replace("  needs empty(y), x != y", "  needs x != y\n  needs empty(y)")
        self.assertEqual(parse_domain(text), parse_domain(DOMAIN))

    def test_a_problem_takes_the_domain_beside_it(self):
        sussman = world("blocks/sussman")
        self.assertEqual(sussman.domain.name, "blocks")
        self.assertEqual(sussman.objects, ("a", "b", "c"))
        self.assertEqual(sussman.goal, (Fact("on", ("a", "b")), Fact("on", ("b", "c"))))

    def test_a_plan_is_one_action_per_line(self):
        plan = parse_plan("# first\n 1. pick-up( A )\n\nwait   # a rest\n")
        self.assertEqual(plan, [(2, Fact("pick-up", ("a",))), (4, Fact("wait"))])


class Mistakes(unittest.TestCase):
    def check(self, read, text, changes):
        self.assertEqual(mistakes(read, text), [])
        for old, new, expected in changes:
            with self.subTest(new):
                self.assertIn(old, text)
                self.assertEqual(mistakes(read, text.replace(old, new, 1)), expected)

    def test_of_a_domain(self):
        self.check(parse_domain, DOMAIN, OF_A_DOMAIN)
        no_action = "1: the domain has no action; write 'action NAME(x, y)'"
        no_name = "1: the domain has no name; start with 'domain NAME'"
        self.assertEqual(mistakes(parse_domain, "domain nothing"), [no_action])
        self.assertEqual(mistakes(parse_domain, ""), [no_action, no_name])

    def test_of_a_problem(self):
        self.check(problem, PROBLEM, OF_A_PROBLEM)

    def test_of_a_plan(self):
        self.assertEqual(
            mistakes(parse_plan, "pick-up(a)\npick up a\n"),
            ["2: 'pick up a' is not an action; write it as stack(a, b), one per line"],
        )

    def test_of_the_files_beside_a_problem(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "monday.problem"
            path.write_text(PROBLEM, encoding="utf-8")
            (Path(folder) / "tea.domain").write_text("", encoding="utf-8")
            with self.assertRaises(LanguageError) as caught:
                load_problem(path)
            self.assertEqual(
                str(caught.exception),
                "line 2: there is no coffee.domain beside the problem; there is: tea",
            )
            (Path(folder) / "coffee.domain").write_text(DOMAIN + "adds tea\n", encoding="utf-8")
            with self.assertRaises(LanguageError) as caught:
                load_problem(path)
            self.assertEqual(caught.exception.path, Path(folder) / "coffee.domain")
            self.assertEqual([m.line for m in caught.exception.mistakes], [9])

    def test_the_worlds_of_the_folder_have_none(self):
        paths = sorted(WORLDS.glob("*/*.problem"))
        self.assertGreater(len(paths), 8)
        for path in paths:
            with self.subTest(path.name):
                self.assertEqual(load_problem(path).name, path.stem)


if __name__ == "__main__":
    unittest.main()
