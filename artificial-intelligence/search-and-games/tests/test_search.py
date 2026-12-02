"""BFS and A* on the minefield: a board worked by hand, the exact costs, and every heuristic against them."""

import unittest

from searchgames.minefield import ADMISSIBLE, COSTS, HEURISTICS, Deminer, Field, FieldError
from searchgames.search import (
    NoSolutionError,
    a_star,
    breadth_first,
    exact_costs,
    reachable,
    uniform_cost,
)

try:
    import numpy
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
except ImportError:  # The comparison with SciPy is skipped without it.
    dijkstra = None

# Small boards for which the cost of every state can be computed: (size, seed).
SMALL = [(size, seed) for size in (3, 4, 5) for seed in range(12)]


class Roads:
    """A problem given as a table of roads, for graphs worked by hand."""

    def __init__(self, roads, start, goal):
        self.roads, self.start, self.goal = roads, start, goal

    def is_goal(self, state):
        return state == self.goal

    def successors(self, state):
        return [(f"to {town}", town, cost) for town, cost in self.roads.get(state, {}).items()]


# The direct road has the fewest actions; the way through B and C is the cheapest.
ROADS = Roads({"A": {"D": 10, "B": 1}, "B": {"C": 1}, "C": {"D": 1}}, "A", "D")


class AlgorithmsByHandTest(unittest.TestCase):
    def test_bfs_finds_the_fewest_actions(self):
        result = breadth_first(ROADS)
        self.assertEqual(result.actions, ("to D",))
        self.assertEqual(result.cost, 10)

    def test_uniform_cost_finds_the_cheapest_path(self):
        result = uniform_cost(ROADS)
        self.assertEqual(result.states, ("A", "B", "C", "D"))
        self.assertEqual(result.cost, 3)
        self.assertEqual(result.expanded, 3)  # A, B and C; the goal is not expanded

    def test_bfs_counts_by_hand(self):
        # A is expanded, D leaves the frontier next and is the goal: one state expanded.
        self.assertEqual(breadth_first(ROADS).expanded, 1)
        self.assertEqual(breadth_first(ROADS).generated, 3)  # A, D and B

    def test_a_state_is_expanded_again_when_a_cheaper_path_turns_up(self):
        # h(B) = 6 is admissible but not consistent: C is expanded at cost 3, before B leads to it at
        # cost 2.
        graph = Roads({"A": {"B": 1, "C": 3}, "B": {"C": 1}, "C": {"D": 5}}, "A", "D")
        result = a_star(graph, {"A": 0, "B": 6, "C": 0, "D": 0}.__getitem__)
        self.assertEqual(result.cost, 7)
        self.assertEqual(result.expanded, 4)  # A, C, B and C again

    def test_no_solution_is_an_error(self):
        closed = Roads({"A": {"B": 1}}, "A", "D")
        for search in (breadth_first, uniform_cost):
            with self.assertRaises(NoSolutionError):
                search(closed)

    def test_a_start_that_is_a_goal(self):
        for search in (breadth_first, uniform_cost):
            result = search(Roads({}, "A", "A"))
            self.assertEqual((result.actions, result.cost, result.expanded), ((), 0, 0))


class BoardTest(unittest.TestCase):
    # S 1 1     The numbers of the cells, with the start at 0. The centre touches both bombs.
    # 1 2 *
    # 1 * 2
    TEXT = "S..\n..*\n.*.\n"

    def test_numbers_follow_the_game(self):
        field = Field.parse(self.TEXT)
        self.assertEqual([field.number(cell) for cell in range(9)], [0, 1, 1, 1, 2, 1, 1, 1, 2])

    def test_numbers_fall_as_bombs_are_disarmed(self):
        field = Field.parse(self.TEXT)
        self.assertEqual(field.number(4, live=0b01), 1)
        self.assertEqual(field.number(4, live=0), 0)

    def test_solution_by_hand(self):
        # Two moves to the centre and one action for each bomb.
        result = breadth_first(Deminer(Field.parse(self.TEXT)))
        self.assertEqual(result.cost, 4)
        self.assertEqual(sum(action.startswith("disarm") for action in result.actions), 2)

    def test_nerves_add_the_live_bombs_around_the_cell_entered(self):
        problem = Deminer(Field.parse(self.TEXT), "nerves")
        costs = {action: cost for action, _, cost in problem.successors((1, 0b11))}
        self.assertEqual(costs, {"left": 1, "right": 2, "down": 3})

    def test_live_bombs_cannot_be_entered_and_disarmed_ones_can(self):
        problem = Deminer(Field.parse(self.TEXT))
        actions = {action: state for action, state, _ in problem.successors((4, 0b11))}
        self.assertEqual(
            actions,
            {
                "up": (1, 0b11),
                "left": (3, 0b11),
                "disarm right": (4, 0b10),
                "disarm down": (4, 0b01),
            },
        )
        actions = {action: state for action, state, _ in problem.successors((4, 0b10))}
        self.assertEqual(actions["right"], (5, 0b10))

    def test_a_drawn_field_has_at_most_n_bombs_and_a_free_start(self):
        for size in (5, 7, 9):
            for seed in range(50):
                field = Field.draw(size, seed)
                self.assertTrue(1 <= len(field.bombs) <= size)
                self.assertNotIn(field.start, field.bombs)

    def test_errors_say_where(self):
        cases = {
            "S..\n.x.\n...\n": "line 2, column 2",
            "S..\n....\n...\n": "line 2 has 4 cells",
            "# a comment\nS..\n..\n...\n": "line 3 has 2 cells",
            "S.S\n...\n...\n": "more than one start",
            "*..\n...\n...\n": "top left cell holds a bomb",
            "S\n": "from 2 to 20 rows",
        }
        for text, message in cases.items():
            with self.subTest(text=text), self.assertRaisesRegex(FieldError, message):
                Field.parse(text)
        with self.assertRaises(FieldError):
            Field.draw(1, 0)
        with self.assertRaises(FieldError):
            Deminer(Field.draw(5, 0), "minutes")


class HeuristicsTest(unittest.TestCase):
    """Every state of 36 small boards, with both cost models, against the exact cost of finishing."""

    @classmethod
    def setUpClass(cls):
        cls.boards = []
        for size, seed in SMALL:
            field = Field.draw(size, seed)
            for costs in COSTS:
                problem = Deminer(field, costs)
                cls.boards.append((field, problem, exact_costs(problem)))

    def test_every_state_can_be_finished(self):
        for _, problem, exact in self.boards:
            self.assertEqual(set(exact), set(reachable(problem)))

    def test_admissible_heuristics_never_overestimate(self):
        checked = 0
        for name in ADMISSIBLE:
            for field, _, exact in self.boards:
                heuristic = HEURISTICS[name](field)
                for state, cost in exact.items():
                    self.assertLessEqual(heuristic(state), cost, (name, field, state))
                    checked += 1
        self.assertGreater(checked, 50_000)

    def test_admissible_heuristics_are_consistent(self):
        # h(s) <= cost(s, s') + h(s') on every edge, so A* never expands a state twice.
        for name in ADMISSIBLE:
            for field, problem, _ in self.boards:
                heuristic = HEURISTICS[name](field)
                for state, edges in reachable(problem).items():
                    for _, successor, cost in edges:
                        self.assertLessEqual(heuristic(state), cost + heuristic(successor))

    def test_the_sum_overestimates_and_can_miss_the_best_path(self):
        overestimates = sum(
            HEURISTICS["sum"](field)(state) > cost
            for field, _, exact in self.boards
            for state, cost in exact.items()
        )
        self.assertGreater(overestimates, 0)
        dearer = [
            a_star(problem, HEURISTICS["sum"](field)).cost > exact[problem.start]
            for field, problem, exact in self.boards
        ]
        self.assertTrue(any(dearer))

    def test_both_is_never_below_the_others(self):
        for field, _, exact in self.boards:
            both = HEURISTICS["both"](field)
            for name in ADMISSIBLE:
                other = HEURISTICS[name](field)
                self.assertTrue(all(both(state) >= other(state) for state in exact))


class SearchesAgreeTest(unittest.TestCase):
    def test_a_star_costs_the_same_as_bfs_when_every_action_costs_one(self):
        for size in (5, 7, 9):
            for seed in range(4):
                field = Field.draw(size, seed)
                problem = Deminer(field)
                expected = breadth_first(problem).cost
                for name in ADMISSIBLE:
                    result = a_star(problem, HEURISTICS[name](field))
                    self.assertEqual(result.cost, expected, (size, seed, name))

    def test_a_star_costs_the_same_as_uniform_cost_with_other_costs(self):
        cheaper_than_bfs = 0
        for size in (5, 7):
            for seed in range(8):
                field = Field.draw(size, seed)
                problem = Deminer(field, "nerves")
                expected = uniform_cost(problem).cost
                cheaper_than_bfs += expected < breadth_first(problem).cost
                for name in ADMISSIBLE:
                    self.assertEqual(a_star(problem, HEURISTICS[name](field)).cost, expected)
        self.assertGreater(cheaper_than_bfs, 0)

    def test_the_path_is_a_real_path_and_costs_what_it_says(self):
        for costs in COSTS:
            field = Field.draw(7, 3)
            problem = Deminer(field, costs)
            for result in (
                breadth_first(problem),
                a_star(problem, HEURISTICS["both"](field)),
                a_star(problem, HEURISTICS["sum"](field)),
            ):
                total = 0
                state = problem.start
                for action, following in zip(result.actions, result.states[1:], strict=True):
                    edges = {a: (s, c) for a, s, c in problem.successors(state)}
                    self.assertEqual(edges[action][0], following)
                    total += edges[action][1]
                    state = following
                self.assertTrue(problem.is_goal(state))
                self.assertEqual(total, result.cost)

    def test_larger_heuristics_expand_fewer_states(self):
        totals = dict.fromkeys(ADMISSIBLE, 0)
        for seed in range(10):
            field = Field.draw(7, seed)
            for name in ADMISSIBLE:
                totals[name] += a_star(Deminer(field), HEURISTICS[name](field)).expanded
        self.assertGreater(totals["zero"], 2 * totals["count"])
        self.assertGreater(totals["count"], 2 * totals["farthest"])
        self.assertGreater(totals["farthest"], totals["both"])
        self.assertGreater(totals["tree"], totals["both"])

    def test_a_weight_keeps_the_cost_within_its_bound(self):
        for seed in range(6):
            field = Field.draw(7, seed)
            problem = Deminer(field, "nerves")
            best = uniform_cost(problem).cost
            for weight in (1.5, 2, 5):
                cost = a_star(problem, HEURISTICS["both"](field), weight).cost
                self.assertTrue(best <= cost <= weight * best)

    @unittest.skipIf(dijkstra is None, "SciPy is not installed")
    def test_scipy_finds_the_same_costs(self):
        for size, seed in ((4, 1), (5, 0), (5, 3)):
            for costs in COSTS:
                problem = Deminer(Field.draw(size, seed), costs)
                graph = reachable(problem)
                index = {state: i for i, state in enumerate(graph)}
                edges = [
                    (index[a], index[b], cost) for a, row in graph.items() for _, b, cost in row
                ]
                rows, columns, weights = zip(*edges, strict=True)
                matrix = csr_matrix((weights, (rows, columns)), shape=(len(graph), len(graph)))
                distances = dijkstra(matrix, indices=index[problem.start])
                goals = [index[state] for state in graph if problem.is_goal(state)]
                self.assertEqual(uniform_cost(problem).cost, numpy.min(distances[goals]))


if __name__ == "__main__":
    unittest.main()
