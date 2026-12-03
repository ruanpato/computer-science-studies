"""The inference: worked by hand with fractions, and against integrals computed by SciPy."""

import math
import random
import unittest
from fractions import Fraction as F
from itertools import pairwise

import numpy as np
from helpers import controller, random_controller
from scipy.integrate import quad

from fuzzy import exact
from fuzzy.analysis import exact_centroid
from fuzzy.inference import METHODS, Grid, NoRuleFires, defuzzify, infer
from fuzzy.language import parse_controller
from fuzzy.model import FuzzySet

STALL = controller("brigadeiro-stall")
CAT = controller("cat-and-keyboard")


class Membership(unittest.TestCase):
    def test_a_triangle_by_hand(self):
        warm = STALL.by_name["temperature"].by_name["warm"]  # 20 26 32
        for x, degree in (
            (19, 0),
            (20, 0),
            (21, F(1, 6)),
            (26, 1),
            (28, F(2, 3)),
            (32, 0),
            (40, 0),
        ):
            self.assertEqual(warm.degree(x), degree, x)

    def test_a_trapezoid_by_hand(self):
        cool = STALL.by_name["temperature"].by_name["cool"]  # 15 15 20 26
        for x, degree in ((14, 0), (15, 1), (20, 1), (23, F(1, 2)), (26, 0)):
            self.assertEqual(cool.degree(x), degree, x)

    def test_a_vertical_side_belongs_to_the_top(self):
        box = FuzzySet("box", tuple(map(F, (10, 10, 20, 20))))
        self.assertEqual([box.degree(x) for x in (F(999, 100), 10, 20, F(2001, 100))], [0, 1, 1, 0])
        self.assertEqual(box.sample(np.array([9.99, 10, 20, 20.01])).tolist(), [0, 1, 1, 0])

    def test_the_array_version_is_the_same_function(self):
        xs = np.linspace(-5, 105, 221)
        for variable in (*STALL.inputs, STALL.output, *CAT.inputs):
            for item in variable.sets:
                one_by_one = [float(item.degree(x)) for x in xs]
                np.testing.assert_allclose(item.sample(xs), one_by_one, atol=1e-12)


class ByHand(unittest.TestCase):
    """The example of the README: 28 °C and 55 % of humidity."""

    def setUp(self):
        self.result = infer(STALL, {"temperature": F(28), "humidity": F(55)})

    def test_fuzzification(self):
        degrees = self.result.degrees
        self.assertEqual(
            [degrees["temperature", s] for s in ("cool", "warm", "hot")], [0, F(2, 3), F(1, 3)]
        )
        self.assertEqual(
            [degrees["humidity", s] for s in ("dry", "pleasant", "sticky")], [0, F(3, 4), F(1, 4)]
        )

    def test_rules(self):
        strengths = [firing.strength for firing in self.result.firings]
        self.assertEqual(strengths, [0, 0, F(2, 3), F(1, 4), 0, F(1, 3), F(1, 4)])

    def test_the_centroid_by_parts(self):
        # Slow is cut at 2/3, brisk at 1/4, fast at 1/3 and gale at 1/4. The area is the one under these
        # lines: up 0..50/3, flat at 2/3 to 100/3, down to 1/4 at 175/4, flat to 225/4, up to 1/3 at 175/3,
        # flat to 275/3, down to 1/4 at 375/4, flat to 100.
        def trapezium(a, b, p, q):
            """Area and moment of the piece from (a, p) to (b, q): a rectangle and a triangle."""
            rectangle, triangle = (b - a) * min(p, q), (b - a) * abs(q - p) / 2
            tip = a + (b - a) * F(2 if q > p else 1, 3)
            return rectangle + triangle, rectangle * (a + b) / 2 + triangle * tip

        corners = [
            (F(0), F(0)), (F(50, 3), F(2, 3)), (F(100, 3), F(2, 3)), (F(175, 4), F(1, 4)),
            (F(225, 4), F(1, 4)), (F(175, 3), F(1, 3)), (F(275, 3), F(1, 3)), (F(375, 4), F(1, 4)),
            (F(100), F(1, 4)),
        ]  # fmt: skip
        parts = [trapezium(a, b, p, q) for (a, p), (b, q) in pairwise(corners)]
        area, moment = sum(a for a, _ in parts), sum(m for _, m in parts)
        self.assertEqual(area, F(11075, 288))
        self.assertEqual(moment / area, F(80725, 1772))
        found = exact.pieces(STALL.output, self.result.heights)
        self.assertEqual([(q.start, q.first) for q in found], corners[:-1])
        self.assertEqual(exact.centroid(found), F(80725, 1772))

    def test_the_sampled_centroid_is_close_to_it(self):
        self.assertAlmostEqual(self.result.output, 80725 / 1772, delta=0.002)

    def test_other_readings_by_hand(self):
        for heat, damp, expected in (
            (15, 0, F(25, 3)),  # only still, whole: the centroid of a right triangle is at a third
            (23, 0, F(925, 42)),  # still and slow at 1/2: flat to 37.5, then down to 0 at 50
            (26, 0, F(25)),  # only slow, whole and symmetric
            (32, 50, F(75)),  # only fast
            (45, 100, F(275, 3)),  # only gale
            (32, 60, F(3275, 42)),  # fast and gale at 1/2, the mirror image of still and slow
        ):
            with self.subTest((heat, damp)):
                result = infer(STALL, {"temperature": heat, "humidity": damp})
                self.assertEqual(exact_centroid(result), expected)
                self.assertAlmostEqual(result.output, float(expected), delta=0.01)


class Defuzzification(unittest.TestCase):
    ys = np.linspace(0, 10, 1001)

    def read(self, curve):
        return [float(defuzzify(self.ys, curve, method)) for method in METHODS]

    def test_a_symmetric_set_gives_its_middle(self):
        triangle = FuzzySet("t", tuple(map(F, (2, 5, 5, 8)))).sample(self.ys)
        np.testing.assert_allclose(self.read(triangle), 5, atol=1e-9)

    def test_a_right_triangle(self):
        # The height is y / 10: the centroid is at 2/3 of 10, the bisector at 10 / sqrt(2).
        expected = [20 / 3, 10 / math.sqrt(2), 10, 10, 10]
        np.testing.assert_allclose(self.read(self.ys / 10), expected, atol=1e-3)

    def test_the_maxima_of_two_plateaus(self):
        curve = np.where((self.ys <= 2) | (self.ys >= 8), 0.5, 0.1)
        centroid, bisector, middle, first, last = self.read(curve)
        np.testing.assert_allclose([centroid, bisector, middle], 5, atol=1e-2)
        self.assertEqual((first, last), (0, 10))  # and the middle of the maxima is not a maximum

    def test_the_bisector_splits_the_area(self):
        rng = np.random.default_rng(146)
        curves = rng.random((50, 1001))
        for curve, at in zip(curves, defuzzify(self.ys, curves, "bisector"), strict=True):
            grid = np.append(self.ys[self.ys < at], at)
            left = np.trapezoid(np.interp(grid, self.ys, curve), grid)
            self.assertAlmostEqual(left / np.trapezoid(curve, self.ys), 0.5, delta=1e-3)

    def test_no_curve_gives_no_number(self):
        for method in METHODS:
            self.assertTrue(math.isnan(defuzzify(self.ys, np.zeros(1001), method)))


class EdgeCases(unittest.TestCase):
    def test_without_a_rule_the_default_is_the_answer(self):
        result = infer(CAT, {"distance": 100})
        self.assertTrue(result.by_default)
        self.assertEqual(result.output, 0)
        self.assertIsNone(exact_centroid(result))
        self.assertEqual(Grid(CAT).outputs({"distance": np.array([100.0])}).tolist(), [0])

    def test_without_a_rule_and_without_a_default_it_is_an_error(self):
        text = (
            "input x from 0 to 9\na is triangle 0 1 2\noutput y from 0 to 1\nb is triangle 0 1 1\n"
        )
        bare = parse_controller(text + "rule if x is a then y is b\n")
        with self.assertRaisesRegex(NoRuleFires, "no rule fires for x = 5"):
            infer(bare, {"x": 5})
        self.assertTrue(np.isnan(Grid(bare).outputs({"x": np.array([5.0])})).all())

    def test_a_reading_outside_the_universe_is_moved_to_its_end(self):
        result = infer(STALL, {"temperature": 60, "humidity": -3})
        self.assertEqual(result.used, {"temperature": 45, "humidity": 0})
        self.assertEqual(result.output, infer(STALL, {"temperature": 45, "humidity": 0}).output)
        outside = {"temperature": np.array([60.0]), "humidity": np.array([-3.0])}
        self.assertAlmostEqual(float(Grid(STALL).outputs(outside)[0]), result.output, places=12)

    def test_readings_that_cannot_be_used(self):
        for readings, text in (
            ({"temperature": math.nan, "humidity": 5}, "not a finite number"),
            ({"temperature": math.inf, "humidity": 5}, "not a finite number"),
            ({"temperature": 30}, "no reading of 'humidity'"),
            ({"temperature": 30, "humidity": 5, "mood": 1}, "no input 'mood'"),
        ):
            with self.subTest(text), self.assertRaisesRegex(ValueError, text):
                infer(STALL, readings)

    def test_too_few_points_are_not_taken_for_a_missing_rule(self):
        with self.assertRaisesRegex(ValueError, "2 points are too few"):
            infer(STALL, {"temperature": 26, "humidity": 0}, points=2)


class AgainstIntegrals(unittest.TestCase):
    """300 random controllers, with gaps, vertical sides, 'or' and 'not'."""

    def test_three_ways_to_the_same_centroid(self):
        rng = random.Random(146)
        fired = 0
        for number in range(300):
            c = random_controller(rng)
            c_readings = {"p": F(rng.randint(0, 200), 2), "q": F(rng.randint(0, 200), 2)}
            arrays = {name: np.array([float(value)]) for name, value in c_readings.items()}
            with self.subTest(number):
                try:
                    result = infer(c, c_readings, points=4001)
                except NoRuleFires:
                    self.assertTrue(np.isnan(Grid(c, 4001).outputs(arrays)).all())
                    continue
                fired += 1

                def height(y, result=result, sets=c.output.sets):
                    clipped = (min(result.heights[s.name], s.degree(y)) for s in sets)
                    return float(max(clipped))

                found = exact.pieces(c.output, result.heights)
                cuts = [float(piece.start) for piece in found] + [100.0]
                area = sum(quad(height, a, b)[0] for a, b in pairwise(cuts))
                moment = sum(quad(lambda y: y * height(y), a, b)[0] for a, b in pairwise(cuts))
                true = float(exact.centroid(found))
                self.assertAlmostEqual(true, moment / area, places=6)
                # The same curve, also between the corners.
                for y in (rng.uniform(0, 100) for _ in range(20)):
                    piece = next(q for q in found if q.start <= y <= q.end)
                    share = (y - piece.start) / (piece.end - piece.start)
                    line = piece.first + (piece.last - piece.first) * share
                    self.assertAlmostEqual(float(line), height(y), places=9)
                self.assertAlmostEqual(result.output, true, delta=0.05)
                # The arrays of `Grid` follow the same steps in another order of operations.
                for method in METHODS:
                    one = infer(c, c_readings, method, 4001).output
                    many = float(Grid(c, 4001).outputs(arrays, method)[0])
                    self.assertAlmostEqual(one, many, places=9)
                    self.assertTrue(0 <= one <= 100)
        self.assertGreater(fired, 200)


if __name__ == "__main__":
    unittest.main()
