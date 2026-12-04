"""The simplex method: cases worked by hand, random programs beside HiGHS, and the proof of each answer."""

import random
import unittest
from dataclasses import replace
from fractions import Fraction

from programs import draw, written

from lp import certificate, highs, sensitivity
from lp.cli import find, names
from lp.model import Model
from lp.simplex import RULES, Result, Step, solve

CASES = (
    ("an empty region", "maximise;x;subject to;x >= 3;x <= 2", "infeasible", None),
    (
        "equalities that disagree",
        "maximise;x;subject to;x + y = 1;2 x + 2 y = 3",
        "infeasible",
        None,
    ),
    (
        "bounds that cross",
        "maximise;x;subject to;x <= 9;bounds;3 <= x <= 2",
        "infeasible",
        None,
    ),
    (
        "a false row without variables",
        "maximise;x;subject to;0 >= 1;x <= 1",
        "infeasible",
        None,
    ),
    (
        "a true row without variables",
        "maximise;x;subject to;0 <= 1;x <= 1",
        "optimal",
        1,
    ),
    ("no upper end", "maximise;x - y;subject to;x - 2 y <= 4", "unbounded", None),
    (
        "no lower end",
        "minimise;x;subject to;x + y <= 4;bounds;x free",
        "unbounded",
        None,
    ),
    (
        "an endless region with a best point",
        "maximise;- x - y;subject to;x + y >= 2",
        "optimal",
        -2,
    ),
    (
        "a redundant equality",
        "maximise;x + 2 y;subject to;x + y = 2;3 x + 3 y = 6",
        "optimal",
        4,
    ),
    (
        "a redundant inequality",
        "maximise;x;subject to;x <= 2;x <= 5;2 x <= 4",
        "optimal",
        2,
    ),
    (
        "equalities alone",
        "minimise;x + y + z;subject to;x + y = 3;y + z = 4",
        "optimal",
        4,
    ),
    (
        "a free variable below zero",
        "minimise;x;subject to;x + y >= -7;y <= 2;bounds;x free",
        "optimal",
        -9,
    ),
    (
        "negative on the right",
        "maximise;x + y;subject to;- x - y >= -5;- x <= -1",
        "optimal",
        5,
    ),
    (
        "bounds and no constraints",
        "maximise;2 x - y;bounds;x <= 3;-1 <= y <= 8",
        "optimal",
        7,
    ),
    ("no constraints and no end", "maximise;x", "unbounded", None),
    ("no constraints and the origin", "minimise;x + y", "optimal", 0),
    (
        "upper bounds alone",
        "maximise;x + y;bounds;-9 <= x <= -3;y free;y <= -1",
        "optimal",
        -4,
    ),
    (
        "a fixed variable",
        "maximise;x + y;subject to;x + y <= 9/2;bounds;x = 4",
        "optimal",
        Fraction(9, 2),
    ),
    ("nothing to improve", "maximise;0 x;subject to;x + y = 3", "optimal", 0),
)


class Case(unittest.TestCase):
    def solved(self, model: Model, rule: str = "bland") -> Result:
        """Solves, and checks the proof of the answer and what HiGHS says."""
        result = solve(model, rule)
        self.assertEqual(certificate.check(model, result), [])
        other = highs.solve(model, False)
        self.assertEqual(result.status, other.status)
        if result.status == "optimal":
            assert result.value is not None
            self.assertAlmostEqual(
                float(result.value), other.value, delta=1e-6 * (1 + abs(other.value))
            )
        return result


class ByHand(Case):
    def test_the_tableaux_of_the_workshop(self) -> None:
        """The five tableaux of the README: each basis, each right side and the last z row."""
        steps: list[Step] = []
        result = solve(find("workshop"), watch=steps.append)
        named = [c.name for c in result.standard.columns]
        self.assertEqual(
            [
                (
                    step.phase,
                    step.kind,
                    " ".join(named[j] for j in step.tableau.basis),
                    " ".join(map(str, step.tableau.right)),
                )
                for step in steps
            ],
            [
                (1, "pivot", "s1 s2 a3", "23 20 2"),
                (1, "feasible", "s1 s2 umbrellas", "19 16 2"),
                (2, "pivot", "s1 s2 umbrellas", "19 16 2"),
                (2, "pivot", "s1 s3 umbrellas", "3 8 10"),
                (2, "optimal", "hats s3 umbrellas", "3/2 35/4 37/4"),
            ],
        )
        last = steps[-1].tableau
        self.assertEqual(" ".join(map(str, last.z[:5])), "0 0 5/4 13/4 0")
        self.assertEqual(result.multipliers, [Fraction(5, 4), Fraction(13, 4), 0])
        self.assertEqual(
            result.point, {"umbrellas": Fraction(37, 4), "hats": Fraction(3, 2)}
        )

    def test_one_small_program_for_each_case(self) -> None:
        """Infeasible, unbounded, redundant, with equalities, free, negative on the right, without constraints, and more."""
        for title, text, status, value in CASES:
            for rule in RULES:
                with self.subTest(title, rule=rule):
                    result = self.solved(written(text), rule)
                    self.assertEqual((result.status, result.value), (status, value))

    def test_an_artificial_variable_that_ends_at_zero(self) -> None:
        """One leaves the basis by a pivot in a row with a zero on the right, and one of a redundant row stays in it."""
        steps: list[Step] = []
        model = written("maximise;x + y;subject to;x + y = 2;x - y = 2;2 x = 4")
        result = solve(model, watch=steps.append)
        self.assertEqual([step.kind for step in steps].count("remove"), 1)
        kinds = [result.standard.columns[j].kind for j in result.tableau.basis]
        self.assertEqual(sorted(kinds), ["artificial", "variable", "variable"])
        self.assertEqual(self.solved(model).point, {"x": 2, "y": 0})

    def test_two_best_points(self) -> None:
        """The objective is parallel to a side: the value is the one of HiGHS, and any point of the side is right."""
        model = written("maximise;2 x + 2 y;subject to;x + y <= 4;x <= 3;y <= 3")
        result = self.solved(model)
        self.assertEqual(result.value, 8)
        assert result.point is not None
        self.assertEqual(model.broken(result.point), [])


class Circles(Case):
    def test_beale_goes_round_with_the_largest_coefficient(self) -> None:
        """Six pivots on ties come back to the first tableau, with the value 0 all the way."""
        steps: list[Step] = []
        model = find("beale")
        result = solve(model, "largest", steps.append)
        self.assertEqual(
            (result.status, result.cycle, result.pivots), ("cycling", 6, [0, 6])
        )
        self.assertEqual({step.tableau.value for step in steps}, {0})
        first, last = (
            dict(zip(step.tableau.basis, step.tableau.rows, strict=True))
            for step in (steps[0], steps[-1])
        )
        self.assertEqual(first, last)
        self.assertEqual(
            certificate.check(model, result),
            ["there is no proof for the answer cycling"],
        )

    def test_bland_never_sees_a_basis_twice(self) -> None:
        """On the example of Beale and on 400 programs with only zeros on the right, where every pivot is a tie."""
        rng = random.Random(155)
        models = [find("beale")]
        for _ in range(400):
            one = draw(rng)
            rows = [replace(row, right=Fraction(0)) for row in one.constraints]
            models.append(replace(one, constraints=rows))
        for model in models:
            steps: list[Step] = []
            solve(model, watch=steps.append)
            seen = [
                (step.phase, tuple(sorted(step.tableau.basis)))
                for step in steps
                if step.kind == "pivot"
            ]
            self.assertEqual(len(seen), len(set(seen)))
        self.assertEqual(self.solved(find("beale")).value, Fraction(5, 4))


class Randomly(Case):
    def test_random_programs_beside_highs(self) -> None:
        """800 programs of every kind, with both rules: the same status, the same value, and a proof of each answer."""
        rng = random.Random(1947)
        found = dict.fromkeys(("optimal", "infeasible", "unbounded"), 0)
        for number in range(800):
            model = draw(rng)
            with self.subTest(number):
                result = self.solved(model)
                found[result.status] += 1
                other = solve(model, "largest")
                if other.status != "cycling":
                    self.assertEqual(
                        (other.status, other.value), (result.status, result.value)
                    )
                    self.assertEqual(certificate.check(model, other), [])
        self.assertGreater(min(found.values()), 100, found)

    def test_the_proofs_notice_what_is_wrong(self) -> None:
        """A worse point, other multipliers, a wrong value and a ray that turns back are each refused."""
        model = find("workshop")
        right = solve(model)
        worse = {"umbrellas": Fraction(2), "hats": Fraction(0)}
        outside = {"umbrellas": Fraction(20), "hats": Fraction(0)}
        for wrong, message in (
            (replace(right, point=worse), "the value is not"),
            (replace(right, point=worse, value=Fraction(18)), "nothing is better"),
            (replace(right, point=outside), "felt does not hold"),
            (
                replace(right, multipliers=[Fraction(5), Fraction(0), Fraction(0)]),
                "nothing is better",
            ),
            (
                replace(right, multipliers=[Fraction(-1), Fraction(9), Fraction(0)]),
                "nothing is better",
            ),
        ):
            self.assertIn(message, "; ".join(certificate.check(model, wrong)))
        castle = find("castle")
        none = replace(solve(castle), multipliers=[Fraction(0)] * 3)
        self.assertIn("do not prove", certificate.check(castle, none)[0])
        kettle = find("kettle")
        back = replace(solve(kettle), ray={"tea": Fraction(1), "biscuits": Fraction(0)})
        self.assertEqual(
            certificate.check(kettle, back), ["the ray does not go on for ever"]
        )


class Sensitivity(unittest.TestCase):
    def test_the_ranges_of_the_workshop(self) -> None:
        """The last tableau by hand: with t metres more, hats = 3/2 + t/2, s3 = 35/4 + t/4 and umbrellas = 37/4 - t/4."""
        result = solve(find("workshop"))
        felt, glue, stall = sensitivity.resources(result)
        self.assertEqual(
            (felt.price, felt.range.low, felt.range.high), (Fraction(5, 4), 20, 60)
        )
        self.assertEqual(
            (glue.price, glue.range.low, glue.range.high),
            (Fraction(13, 4), Fraction(23, 3), 23),
        )
        self.assertEqual(
            (stall.price, stall.range.low, stall.range.high), (0, None, Fraction(43, 4))
        )
        umbrellas, hats = sensitivity.activities(result)
        self.assertEqual(
            (umbrellas.range.low, umbrellas.range.high), (Fraction(14, 3), 14)
        )
        self.assertEqual(
            (hats.range.low, hats.range.high), (Fraction(9, 2), Fraction(27, 2))
        )

    def test_the_range_of_a_right_side_by_solving_again(self) -> None:
        """Inside the range the value moves by the price, at both ends and in the middle. Past its end it never does better."""
        inside = beyond = 0
        for model, result in optimal(1951):
            assert result.value is not None
            for i, one in enumerate(sensitivity.resources(result)):

                def again(
                    right: Fraction, i: int = i, model: Model = model
                ) -> Fraction | None:
                    rows = list(model.constraints)
                    rows[i] = replace(rows[i], right=right)
                    return solve(replace(model, constraints=rows)).value

                for right in places(one.right, one.range):
                    self.assertEqual(
                        again(right), result.value + one.price * (right - one.right)
                    )
                    inside += 1
                if one.range.high is not None:
                    past = again(one.range.high + 1)
                    if past is not None:
                        line = result.value + one.price * (
                            one.range.high + 1 - one.right
                        )
                        self.assertLessEqual(model.sign * past, model.sign * line)
                        beyond += past != line
        self.assertGreater(inside, 300)
        self.assertGreater(beyond, 30)

    def test_the_range_of_a_factor_by_solving_again(self) -> None:
        """Inside the range the point stays the best one, at both ends and in the middle."""
        inside = 0
        for model, result in optimal(1952):
            assert result.point is not None
            for one in sensitivity.activities(result):
                for factor in places(one.factor, one.range):
                    objective = {**model.objective, one.name: factor}
                    changed = replace(model, objective=objective)
                    self.assertEqual(solve(changed).value, changed.value(result.point))
                    inside += 1
        self.assertGreater(inside, 300)

    def test_the_prices_are_the_ones_of_highs(self) -> None:
        """When no basic variable is zero the prices are unique, and SciPy gives the same marginals."""
        compared = 0
        for model, result in optimal(1975, 400):
            if 0 in result.tableau.right:
                continue
            other = highs.solve(model, False)
            assert other.multipliers is not None
            for mine, its in zip(result.multipliers, other.multipliers, strict=True):
                self.assertAlmostEqual(float(mine), its, places=6)
            compared += 1
        self.assertGreater(compared, 30)


def optimal(seed: int, count: int = 200) -> list[tuple[Model, Result]]:
    """The programs with a best point, among some random ones and the examples."""
    rng = random.Random(seed)
    models = [draw(rng) for _ in range(count)] + [
        find(name).relaxed() for name in names()
    ]
    solved = [(model, solve(model)) for model in models]
    return [(model, result) for model, result in solved if result.status == "optimal"]


def places(centre: Fraction, span: sensitivity.Range) -> list[Fraction]:
    """The two ends of a range, or a point 100 away from the centre where it has none, and two points between."""
    low = centre - 100 if span.low is None else span.low
    high = centre + 100 if span.high is None else span.high
    return [low, (low + centre) / 2, (centre + high) / 2, high]


if __name__ == "__main__":
    unittest.main()
