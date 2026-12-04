"""Branch and bound: every whole point counted, random programs beside HiGHS, and the answers that are not a point."""

import itertools
import math
import random
import unittest
from dataclasses import replace
from fractions import Fraction

from programs import draw, written

from lp import highs
from lp.branch import branch_and_bound, check, grain, rounded
from lp.cli import find
from lp.demo import CAFES
from lp.model import Model
from lp.simplex import solve
from lp.tour import disjoint, distance, program, read_cities, solve_tour


def counted(model: Model) -> Fraction | None:
    """The best value over every point of the box, when all the variables are whole and have two bounds."""
    sides = []
    for one in model.variables:
        assert one.lower is not None and one.upper is not None
        sides.append(range(math.ceil(one.lower), math.floor(one.upper) + 1))
    values = []
    for place in itertools.product(*sides):
        point = {name: Fraction(v) for name, v in zip(model.names, place, strict=True)}
        if not model.broken(point):
            values.append(model.sign * model.value(point))
    return model.sign * max(values) if values else None


def only(model: Model, names: list[str]) -> Model:
    """The program with some of its variables, all of them whole."""
    return replace(
        model,
        objective={n: model.objective[n] for n in names},
        variables=[
            replace(v, integer=True) for v in model.variables if v.name in names
        ],
        constraints=[
            replace(row, terms={n: f for n, f in row.terms.items() if n in names})
            for row in model.constraints
        ],
    )


class Whole(unittest.TestCase):
    def test_every_point_of_the_box(self) -> None:
        """300 programs with up to three whole variables between two bounds: the same value as trying every point."""
        rng = random.Random(1960)
        solved = 0
        for number in range(300):
            drawn = draw(rng, boxed=True)
            model = only(drawn, drawn.names[:3])
            with self.subTest(number):
                search, best = branch_and_bound(model), counted(model)
                self.assertEqual(
                    search.status, "infeasible" if best is None else "optimal"
                )
                self.assertEqual(search.value, best)
                self.assertEqual(check(model, search), [])
                solved += best is not None
        self.assertGreater(solved, 60)

    def test_random_programs_beside_highs(self) -> None:
        """400 programs, some with variables that may be fractions: the same status and the same value."""
        rng = random.Random(1961)
        found = {"optimal": 0, "infeasible": 0}
        for number in range(400):
            model = draw(rng, integer=True, boxed=True)
            with self.subTest(number):
                search, other = branch_and_bound(model), highs.solve(model, True)
                self.assertEqual(check(model, search), [])
                self.assertEqual(search.status, other.status)
                found[search.status] += 1
                if search.value is not None:
                    near = 1e-5 * (1 + abs(other.value))
                    self.assertAlmostEqual(float(search.value), other.value, delta=near)
        self.assertGreater(min(found.values()), 60, found)

    def test_programs_without_bounds(self) -> None:
        """300 programs of every kind: each answer has its proof, and the few without one say that they stopped."""
        rng = random.Random(1962)
        found = dict.fromkeys(("optimal", "infeasible", "unbounded", "limit"), 0)
        for number in range(300):
            model = draw(rng, integer=True)
            with self.subTest(number):
                search = branch_and_bound(model, nodes=100)
                self.assertEqual(check(model, search), [])
                self.assertLessEqual(search.solved, 100)
                found[search.status] += 1
        stopped = found.pop("limit")
        self.assertGreater(min(found.values()), 30, found)
        self.assertLess(stopped, 15)

    def test_the_circus(self) -> None:
        """No way to round the best fractions is as good as the best whole plan, and the nearest one breaks a line."""
        model = find("circus")
        best = solve(model).point
        assert best is not None
        ways = []
        for ups in itertools.product((0, 1), repeat=4):
            point = {
                name: Fraction(math.floor(value) + up)
                for (name, value), up in zip(best.items(), ups, strict=True)
            }
            if not model.broken(point):
                ways.append(model.value(point))
        self.assertEqual((len(ways), max(ways)), (3, 3910))
        self.assertEqual(branch_and_bound(model).value, 3975)
        nearest = {name: Fraction(round(value)) for name, value in best.items()}
        self.assertEqual(model.broken(nearest), ["glitter does not hold"])

    def test_bounds_that_are_fractions(self) -> None:
        """A whole variable from 1/3 to 7/2 goes from 1 to 3, and there is none from 1/3 to 2/3. HiGHS is asked the same."""
        model = written("maximise;7 x;bounds;1/3 <= x <= 7/2;integer;x")
        self.assertEqual(branch_and_bound(model).value, 21)
        self.assertEqual(highs.solve(model, True).value, 21)
        none = written("maximise;x;bounds;1/3 <= x <= 2/3;integer;x")
        search = branch_and_bound(none)
        self.assertEqual((search.status, check(none, search)), ("infeasible", []))
        self.assertEqual(highs.solve(none, True).status, "infeasible")

    def test_the_step_of_the_objective(self) -> None:
        """9 x + 6 y is a multiple of 3, x / 2 + y / 3 of 1/6, and there is no step with a variable that may be a fraction."""
        for text, step in (
            ("maximise;9 x + 6 y;integer;x y", 3),
            ("maximise;1/2 x + 1/3 y;integer;x y", Fraction(1, 6)),
            ("maximise;9 x + 6 y;integer;x", None),
            ("maximise;9 x + 0 y;integer;x", 9),
            ("maximise;0 x;integer;x", None),
        ):
            self.assertEqual(grain(written(text)), step)


class Endless(unittest.TestCase):
    def test_no_best_whole_point(self) -> None:
        """The steps of the ray are made whole: x grows by 3 when y grows by 2, and never by 1."""
        model = written("maximise;x;subject to;2 x - 3 y = 1;integer;x y")
        search = branch_and_bound(model)
        self.assertEqual((search.status, search.ray), ("unbounded", {"x": 3, "y": 2}))
        self.assertEqual(check(model, search), [])
        half = replace(search, ray={"x": Fraction(3, 2), "y": Fraction(1)})
        self.assertEqual(check(model, half), ["the ray leaves the whole points"])
        still = replace(search, ray={"x": Fraction(0), "y": Fraction(0)})
        self.assertEqual(check(model, still), ["the ray does not go on for ever"])

    def test_an_endless_region_without_whole_points(self) -> None:
        """Where 2 x = 1 nothing is whole, although y grows for ever: the answer is that there is no point."""
        model = written("maximise;y;subject to;2 x = 1;integer;x y")
        search = branch_and_bound(model)
        self.assertEqual((search.status, check(model, search)), ("infeasible", []))

    def test_the_limit_of_nodes(self) -> None:
        """The socks have no whole point and no finite proof by boxes. The search stops where it was told, and does not guess."""
        for nodes in (1, 2, 75):
            search = branch_and_bound(find("socks"), nodes)
            self.assertEqual(
                (search.status, search.solved, search.point), ("limit", nodes, None)
            )

    def test_a_search_that_stopped(self) -> None:
        """Wherever it stops, the answer is between the best point so far and the bound."""
        model = find("circus")
        for nodes in range(1, 7):
            search = branch_and_bound(model, nodes)
            assert search.bound is not None
            self.assertEqual(search.status, "limit")
            self.assertGreaterEqual(search.bound, 3975)
            self.assertLessEqual(search.value or 0, 3975)
        self.assertEqual(branch_and_bound(model, 7).status, "optimal")


class Proofs(unittest.TestCase):
    def test_a_tree_with_something_missing_is_refused(self) -> None:
        """A worse point called the best one, a wrong value, a half hat, and a closed box with other multipliers."""
        model = find("workshop")
        search = branch_and_bound(model)
        self.assertEqual(check(model, search), [])
        worse = {"umbrellas": Fraction(9), "hats": Fraction(1)}
        told = check(model, replace(search, point=worse, value=Fraction(88)))
        self.assertTrue(
            told and all("is closed without a proof" in line for line in told), told
        )
        self.assertIn(
            "the value is not", check(model, replace(search, value=Fraction(91)))[0]
        )
        half = {"umbrellas": Fraction(17, 2), "hats": Fraction(2)}
        self.assertIn(
            "umbrellas is not whole", check(model, replace(search, point=half))
        )
        for node in search.nodes:
            if not node.children:
                kept, node.multipliers = node.multipliers, [Fraction(-1)] * 3
                told = check(model, search)
                self.assertEqual(
                    told, [f"node {node.number} is closed without a proof"]
                )
                node.multipliers = kept

    def test_rounding_the_bounds(self) -> None:
        """Only the bounds of the whole variables move."""
        model = written(
            "maximise;x + y;bounds;-5/2 <= x <= 5/2;-5/2 <= y <= 5/2;integer;x"
        )
        x, y = rounded(model).variables
        self.assertEqual((x.lower, x.upper), (-2, 2))
        self.assertEqual((y.lower, y.upper), (Fraction(-5, 2), Fraction(5, 2)))


class Tours(unittest.TestCase):
    def test_small_maps_against_every_order(self) -> None:
        """40 maps of 4 to 7 cities: the length of the best of all the orders."""
        rng = random.Random(1954)
        for number in range(40):
            count = rng.randint(4, 7)
            cities = [
                (float(rng.randint(0, 99)), float(rng.randint(0, 99)))
                for _ in range(count)
            ]

            def length(order: tuple[int, ...], cities: list = cities) -> int:
                around = itertools.pairwise((*order, order[0]))
                return sum(distance(cities[a], cities[b]) for a, b in around)

            with self.subTest(number):
                tour = solve_tour(cities)
                orders = itertools.permutations(range(1, count))
                self.assertEqual(
                    tour.length, min(length((0, *order)) for order in orders)
                )
                self.assertEqual(
                    tour.length, length(tuple(city - 1 for city in tour.order))
                )
                self.assertEqual(sorted(tour.order), list(range(1, count + 1)))

    def test_two_groups_of_cities(self) -> None:
        """Two triangles far apart: the first program makes a tour of each one, which breaks two sets, and the last none."""
        near = [(0.0, 0.0), (0.0, 9.0), (9.0, 0.0)]
        far = [(500.0, 0.0), (500.0, 9.0), (509.0, 0.0)]
        tour = solve_tour(near + far)
        self.assertEqual((tour.rounds[0].sets, tour.rounds[0].broken), (0, 2))
        self.assertEqual(tour.rounds[-1].broken, 0)
        self.assertLess(tour.rounds[0].length, 100)
        self.assertGreater(tour.length, 980)
        self.assertEqual(len(program(near + far, [(0, 1, 2)]).constraints), 7)
        self.assertEqual(
            disjoint([(0, 1), (1, 2), (3, 4), (0, 5, 6)]), [(0, 1), (3, 4)]
        )

    def test_the_cafes_of_travelling_salesman(self) -> None:
        """The length that the exact solution of travelling-salesman finds for its 13 cafes, 3,482."""
        self.assertEqual(solve_tour(read_cities(CAFES)).length, 3482)


if __name__ == "__main__":
    unittest.main()
