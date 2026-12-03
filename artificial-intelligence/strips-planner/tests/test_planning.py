"""The actions, the plans and the estimates, against sets of facts and searches that know no shortcut."""

import ast
import math
import random
import unittest
from collections import Counter
from dataclasses import replace

from helpers import ROOT, every_action, random_problem, shortest, world

from strips.ground import bits, ground
from strips.heuristics import HEURISTICS, Relaxation, goal_count
from strips.language import parse_domain, parse_problem
from strips.measure import distances, explore, one_at_a_time, quality
from strips.model import Fact
from strips.search import METHODS, Space, always_shortest, solve
from strips.validate import validate

SMALL = ("blocks/sussman", "blocks/knot", "blocks/turn-4", "sofa/film-night", "delivery/lookout")
TWINS = """\
domain twins: an action whose two parameters can be the same object
predicate here(x)
predicate tired(x)
action swap(x, y)
  needs here(x)
  adds here(y)
  deletes here(x)
action nap(x)
  adds tired(x)
"""


def facts(outcome) -> list[Fact]:
    return [Fact(step.schema.name, step.arguments) for step in outcome.steps]


class Actions(unittest.TestCase):
    def compare(self, problem) -> int:
        task = ground(problem)
        graph = explore(task, 10_000)
        for state in graph:
            found = {
                name: task.decode(after) | task.constant
                for name, after, _ in Space(task, 1).successors(state)
                if after != state
            }
            self.assertEqual(found, every_action(problem, task.decode(state) | task.constant))
        return len(graph)

    def test_every_state_has_the_actions_that_the_schemas_give_when_tried_one_by_one(self):
        for name in SMALL:
            with self.subTest(name):
                self.compare(world(name))

    def test_so_it_is_in_random_problems(self):
        rng = random.Random(147)
        visited = [self.compare(random_problem(rng)) for _ in range(150)]
        self.assertGreater(max(visited), 20)

    def test_one_object_for_two_parameters_and_a_parameter_that_nothing_needs(self):
        text = "problem p\ndomain twins\nobjects ana, bia\nstart here(ana)\ngoal here(bia)"
        problem = parse_problem(text, lambda name: parse_domain(TWINS))
        # swap(ana, ana) deletes and adds the same fact, so it changes nothing and is not kept.
        self.assertEqual(
            list(map(str, ground(problem).steps)),
            ["swap(ana, bia)", "swap(bia, ana)", "nap(ana)", "nap(bia)"],
        )
        self.assertEqual(self.compare(problem), 2 * 4)

    def test_facts_that_no_action_changes_are_not_in_the_states(self):
        task = ground(world("delivery/lookout"))
        self.assertEqual({fact.predicate for fact in task.constant}, {"fits", "way"})
        self.assertEqual({fact.predicate for fact in task.facts}, {"at", "in"})

    def test_the_states_of_the_blocks_world_are_as_many_as_the_formula_says(self):
        def standing(n: int) -> int:
            return sum(
                math.comb(n - 1, k - 1) * math.factorial(n) // math.factorial(k)
                for k in range(1, n + 1)
            )

        self.assertEqual([standing(n) for n in range(1, 6)], [1, 3, 13, 73, 501])
        for n in (3, 4, 5):
            graph = explore(ground(world(f"blocks/turn-{n}")), 10_000)
            self.assertEqual(len(graph), standing(n) + n * standing(n - 1))


class Plans(unittest.TestCase):
    def test_every_plan_of_every_method_is_accepted_by_the_validator(self):
        for name in (*SMALL, "blocks/fridge", "blocks/turn-6"):
            problem = world(name)
            task = ground(problem)
            for method in METHODS:
                with self.subTest(f"{name}, {method}"):
                    outcome = solve(task, method)
                    self.assertEqual(outcome.steps is None, name == "blocks/knot")
                    if outcome.steps is not None:
                        self.assertEqual(validate(problem, facts(outcome)).wrong, "")

    def test_breadth_first_plans_are_as_short_as_trying_every_sequence_of_actions(self):
        for name, length in (
            ("blocks/sussman", 6),
            ("blocks/turn-3", 6),
            ("blocks/turn-4", 8),
            ("sofa/film-night", 2),
        ):
            with self.subTest(name):
                problem = world(name)
                self.assertEqual(shortest(problem, length), length)
                self.assertEqual(len(solve(ground(problem)).steps), length)

    def test_so_they_are_from_every_state_of_three_blocks(self):
        sussman = world("blocks/sussman")
        task = ground(sussman)
        lengths = Counter()
        for state in explore(task, 100):
            length = len(solve(replace(task, start=state)).steps)
            lengths[length] += 1
            problem = replace(sussman, start=tuple(task.decode(state)))
            self.assertEqual(shortest(problem, 8), length)
        self.assertEqual(sum(lengths.values()), 22)
        self.assertEqual(max(lengths), 8)

    def test_in_random_problems_the_methods_agree_where_they_must(self):
        rng = random.Random(1971)
        seen = Counter()
        for _ in range(400):
            problem = random_problem(rng)
            task = ground(problem)
            outcomes = {method: solve(task, method) for method in METHODS}
            best = outcomes["breadth-first"].steps
            if best is None:
                seen["without a plan"] += 1
                self.assertTrue(all(outcome.steps is None for outcome in outcomes.values()))
                continue
            seen["with a plan"] += 1
            if len(best) <= 5:
                self.assertEqual(shortest(problem, 5), len(best))
            for method, outcome in outcomes.items():
                self.assertTrue(validate(problem, facts(outcome)).valid)
                if always_shortest(task, method):
                    self.assertEqual(len(outcome.steps), len(best), method)
                elif len(outcome.steps) > len(best):
                    seen[f"longer with {method}"] += 1
        # The sample has what the checks above are about.
        self.assertGreater(seen["without a plan"], 20)
        self.assertGreater(seen["with a plan"], 100)
        self.assertGreater(seen["longer with goal-count"], 0)

    def test_a_goal_that_no_action_gives_is_refused_without_a_search(self):
        sofa = world("sofa/film-night")
        self.assertEqual(sofa.start[1], Fact("in-kitchen", ("popcorn",)))
        task = ground(replace(sofa, start=(sofa.start[0], *sofa.start[2:])))
        self.assertEqual(task.hopeless, (Fact("on-sofa", ("popcorn",)),))
        self.assertEqual((solve(task).steps, solve(task).expanded), (None, 0))

    def test_the_limit_stops_the_search_and_says_so(self):
        outcome = solve(ground(world("blocks/turn-5")), limit=50)
        self.assertTrue(outcome.stopped)
        self.assertEqual((outcome.steps, outcome.expanded), (None, 50))

    def test_a_goal_that_is_already_there_has_the_empty_plan(self):
        sussman = world("blocks/sussman")
        for method in METHODS:
            outcome = solve(ground(replace(sussman, goal=sussman.start)), method)
            self.assertEqual((outcome.steps, outcome.expanded), ((), 0))


class Estimates(unittest.TestCase):
    def test_goal_share_and_rounds_are_never_too_high_and_never_jump(self):
        rng = random.Random(2001)
        tasks = [ground(world(name)) for name in SMALL]
        tasks += [ground(random_problem(rng)) for _ in range(150)]
        checked = 0
        for task in tasks:
            graph = explore(task, 10_000)
            exact = distances(task, graph)
            if not exact:
                continue
            checked += 1
            for name in ("goal-share", "rounds"):
                found = quality(graph, exact, HEURISTICS[name](task))
                self.assertEqual((found.too_high, found.jumps), (0, 0), name)
            if task.most_goals <= 1:
                found = quality(graph, exact, goal_count(task))
                self.assertEqual((found.too_high, found.jumps), (0, 0))
        self.assertGreater(checked, 50)

    def test_an_infinite_estimate_means_that_there_is_no_way(self):
        rng = random.Random(7)
        infinite = 0
        for _ in range(200):
            task = ground(random_problem(rng))
            graph = explore(task, 10_000)
            exact = distances(task, graph)
            for name in ("rounds", "relaxed-plan"):
                estimate = HEURISTICS[name](task)
                for state in graph:
                    if estimate(state) == math.inf:
                        infinite += 1
                        self.assertNotIn(state, exact)
                    elif state in exact:
                        self.assertEqual(estimate(state) == 0, exact[state] == 0)
        self.assertGreater(infinite, 0)

    def test_the_relaxed_plan_reaches_the_goal_when_nothing_is_deleted(self):
        rng = random.Random(5)
        tasks = [ground(world(name)) for name in SMALL]
        tasks += [ground(random_problem(rng)) for _ in range(100)]
        checked = 0
        for task in tasks:
            relaxation = Relaxation(task)
            for state in explore(task, 10_000):
                plan = relaxation.plan(state)
                if plan is None:
                    continue
                checked += 1
                reached = state
                for _, step in plan:
                    self.assertEqual(step.needs & ~reached, 0)
                    reached |= step.adds
                self.assertEqual(task.goal & ~reached, 0)
        self.assertGreater(checked, 500)

    def test_the_rounds_and_the_relaxed_plan_of_the_sussman_anomaly_by_hand(self):
        task = ground(world("blocks/sussman"))
        relaxation = Relaxation(task)
        new = [
            {str(task.facts[i]) for i in bits(layer)} for layer, _ in relaxation.layers(task.start)
        ]
        self.assertEqual(new[0], {"holding(b)", "holding(c)", "clear(a)"})
        self.assertEqual(len(new), 3)
        self.assertIn("on(b, c)", new[1])
        self.assertIn("on(a, b)", new[2])
        self.assertEqual(
            {(i, str(step)) for i, step in relaxation.plan(task.start)},
            {
                (1, "unstack(c, a)"),
                (1, "pick-up(b)"),
                (2, "stack(b, c)"),
                (2, "pick-up(a)"),
                (3, "stack(a, b)"),
            },
        )

    def test_the_tray_gives_three_goals_at_once_and_the_goal_count_misses_it(self):
        task = ground(world("sofa/film-night"))
        self.assertEqual(task.most_goals, 3)
        self.assertEqual(
            {method: len(solve(task, method).steps) for method in METHODS},
            {
                "breadth-first": 2,
                "goal-count": 3,
                "goal-share": 2,
                "rounds": 2,
                "relaxed-plan": 3,
            },
        )

    def test_goals_one_at_a_time_undo_each_other_in_the_sussman_anomaly(self):
        task = ground(world("blocks/sussman"))
        first, second = (1 << task.position[Fact("on", pair)] for pair in (("a", "b"), ("b", "c")))
        for order, lengths, broken in (
            ((first, second), [4, 4, 2], [0, first, 0]),
            ((second, first), [2, 6, 4, 2], [0, second, first, 0]),
        ):
            turns, done = one_at_a_time(task, order)
            self.assertTrue(done)
            self.assertEqual([len(turn.steps) for turn in turns], lengths)
            self.assertEqual([turn.broken for turn in turns], broken)


class Validation(unittest.TestCase):
    def test_it_says_what_is_wrong_and_where(self):
        take, put = Fact("unstack", ("c", "a")), Fact("put-down", ("c",))
        tray = Fact("carry-tray", ("popcorn", "popcorn", "blanket"))
        missing = "the goal is not there at the end: on(a, b), on(b, c)"
        actions = "there is: pick-up, put-down, unstack, stack"
        for name, steps, wrong, position in (
            ("blocks/sussman", [take, put], missing, None),
            ("blocks/sussman", [take, take], "it needs on(c, a), clear(c), hand-empty", 1),
            (
                "blocks/sussman",
                [Fact("throw", ("c",))],
                f"there is no action 'throw'; {actions}",
                0,
            ),
            (
                "blocks/sussman",
                [take, Fact("put-down", ("z",))],
                "there is no object 'z'",
                1,
            ),
            (
                "blocks/sussman",
                [Fact("put-down", ("c", "a"))],
                "put-down(c, a) must be written as put-down(x)",
                0,
            ),
            ("sofa/film-night", [tray], "x and y cannot both be popcorn", 0),
        ):
            with self.subTest(wrong):
                verdict = validate(world(name), steps)
                self.assertEqual((verdict.wrong, verdict.position), (wrong, position))

    def test_a_plan_without_one_of_its_actions_is_refused(self):
        for name in ("blocks/sussman", "blocks/fridge", "delivery/lookout"):
            problem = world(name)
            plan = facts(solve(ground(problem)))
            for i in range(len(plan)):
                self.assertFalse(validate(problem, plan[:i] + plan[i + 1 :]).valid)

    def test_it_uses_nothing_of_the_planner(self):
        tree = ast.parse((ROOT / "strips" / "validate.py").read_text(encoding="utf-8"))
        modules = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
        self.assertEqual(
            {name for name in modules if name.startswith(("strips", "searchgames"))},
            {"strips.model"},
        )


if __name__ == "__main__":
    unittest.main()
