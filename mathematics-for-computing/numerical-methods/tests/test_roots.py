"""Bisection, Newton and the secant method: worked cases, error bounds, and every way each one fails."""

import math
import unittest
from decimal import Decimal, localcontext

import numpy as np

from numerical_methods import (
    CycleError,
    DivergedError,
    InvalidInputError,
    NoSignChangeError,
    NotARootError,
    NotConvergedError,
    UndefinedValueError,
    ZeroDerivativeError,
    bisection,
    newton,
    secant,
)
from numerical_methods.problems import DUCK_DEPTH, duck, duck_slope


def square(x):
    return x * x - 2


def double(x):
    return 2 * x


class Bisection(unittest.TestCase):
    def test_the_first_midpoints_of_the_square_root_of_two(self) -> None:
        """On [1, 2] the midpoints are 1.5, 1.25, 1.375 and 1.4375, as by hand."""
        points = [step.x for step in bisection(square, 1.0, 2.0).steps]
        self.assertEqual(points[:4], [1.5, 1.25, 1.375, 1.4375])

    def test_the_error_is_never_above_the_bound(self) -> None:
        """After k iterations the midpoint is at most (b - a) / 2^k from the root."""
        run = bisection(duck, 0.0, 1.0)
        for k, step in enumerate(run.steps, start=1):
            self.assertEqual(step.change, 0.5**k)
            self.assertLessEqual(abs(step.x - DUCK_DEPTH), step.change + 1e-15)

    def test_the_number_of_iterations_is_known_in_advance(self) -> None:
        """An error of 1e-6 on an interval of length 1 takes ceil(log2(1e6)) = 20 halvings."""
        self.assertEqual(bisection(square, 1.0, 2.0, tol=1e-6).iterations, 20)

    def test_it_stops_when_no_number_is_left_between_the_ends(self) -> None:
        """With a tolerance below the spacing of the doubles it ends at the root rounded to a double."""
        run = bisection(square, 1.0, 2.0, tol=1e-300)
        self.assertLess(abs(run.root - math.sqrt(2)), 5e-16)
        self.assertLess(run.iterations, 60)

    def test_a_root_at_an_end_is_found_without_iterating(self) -> None:
        run = bisection(lambda x: x, 0.0, 3.0)
        self.assertEqual((run.root, run.iterations), (0.0, 0))
        self.assertEqual(bisection(lambda x: x - 3, 0.0, 3.0).root, 3.0)

    def test_no_change_of_sign_is_refused(self) -> None:
        """x^2 + 1 has no root, and (x - 1)^2 touches the axis without crossing it: both look the same."""
        for f in (lambda x: x * x + 1, lambda x: (x - 1) ** 2):
            with self.assertRaisesRegex(NoSignChangeError, "same sign"):
                bisection(f, 0.0, 3.0)

    def test_tiny_values_of_opposite_signs_are_still_a_change_of_sign(self) -> None:
        """f(a) f(b) would underflow to 0 here; the signs are compared instead."""
        self.assertAlmostEqual(bisection(lambda x: 1e-200 * x, -1.0, 2.0).root, 0)

    def test_a_pole_and_a_jump_are_not_roots(self) -> None:
        """1/x and a step change sign without being zero."""
        with self.assertRaisesRegex(NotARootError, "pole or a jump"):
            bisection(lambda x: 1 / x, -1.0, 2.0)
        with self.assertRaises(NotARootError):
            bisection(lambda x: 1.0 if x > 0.3 else -1.0, 0.0, 1.0)

    def test_a_point_where_f_does_not_exist_is_named(self) -> None:
        """The first midpoint of [-1, 1] is the pole itself."""
        with self.assertRaisesRegex(UndefinedValueError, "x = 0"):
            bisection(lambda x: 1 / x, -1.0, 1.0)
        with self.assertRaisesRegex(UndefinedValueError, "x = -1"):
            bisection(math.sqrt, -1.0, 1.0)

    def test_wrong_arguments_are_refused(self) -> None:
        for arguments in ((2.0, 1.0), (1.0, 1.0), (1.0, math.inf), (math.nan, 2.0)):
            with self.assertRaises(InvalidInputError):
                bisection(square, *arguments)
        with self.assertRaises(InvalidInputError):
            bisection(square, 1.0, 2.0, tol=0)

    def test_too_few_iterations_return_what_was_found(self) -> None:
        """The error carries the last midpoint, for whoever wants it anyway."""
        with self.assertRaises(NotConvergedError) as caught:
            bisection(square, 1.0, 2.0, max_iterations=4)
        self.assertEqual(caught.exception.result.root, 1.4375)


class Newton(unittest.TestCase):
    def test_the_first_steps_for_the_square_root_of_two(self) -> None:
        """From 1: 3/2, 17/12, 577/408, the fractions of the Babylonian rule."""
        points = [step.x for step in newton(square, double, 1.0).steps]
        for got, want in zip(points, (3 / 2, 17 / 12, 577 / 408), strict=False):
            self.assertAlmostEqual(got, want, places=15)

    def test_it_stops_at_the_first_small_step(self) -> None:
        """The steps for the square root of 2 are 1/2, 1/12 and 1/408: with a tolerance of 0.01 it takes three."""
        self.assertEqual(newton(square, double, 1.0, tol=0.01).iterations, 3)
        self.assertEqual(newton(square, double, 1.0, tol=0.1).iterations, 2)

    def test_the_duck(self) -> None:
        """The depth of the duck has a closed form, 1 - 2 cos 80 degrees."""
        run = newton(duck, duck_slope, 1.0)
        self.assertAlmostEqual(run.root, DUCK_DEPTH, places=15)
        self.assertEqual(run.iterations, 5)

    def test_it_needs_one_step_for_a_line(self) -> None:
        """The tangent of a line is the line: one step lands on the root."""
        run = newton(lambda x: 4 * x - 10, lambda _: 4, 100.0)
        self.assertEqual([step.x for step in run.steps], [2.5])

    def test_it_also_runs_on_decimals(self) -> None:
        """With 100 digits the same code gives 99 digits of the square root of 2."""
        with localcontext() as context:
            context.prec = 100
            run = newton(square, double, Decimal(1), tol=Decimal(10) ** -60)
            self.assertLess(abs(run.root - Decimal(2).sqrt()), Decimal(10) ** -98)

    def test_a_zero_derivative_stops_it(self) -> None:
        """The duck's cubic is flat at 0 and at 2: the tangent never meets the axis."""
        for start in (0.0, 2.0):
            with self.assertRaisesRegex(ZeroDerivativeError, "horizontal"):
                newton(duck, duck_slope, start)

    def test_a_root_where_the_derivative_is_zero_is_still_a_root(self) -> None:
        """Starting on the double root of (x - 1)^2 there is nothing to divide."""
        run = newton(lambda x: (x - 1) ** 2, lambda x: 2 * (x - 1), 1.0)
        self.assertEqual((run.root, run.iterations), (1.0, 0))

    def test_a_cycle_is_recognised(self) -> None:
        """x^3 - 2x + 2 sends 0 to 1 and 1 to 0 for ever."""
        with self.assertRaisesRegex(CycleError, "after 2 iterations") as caught:
            newton(lambda x: x**3 - 2 * x + 2, lambda x: 3 * x**2 - 2, 0.0)
        points = [step.x for step in caught.exception.result.steps]
        self.assertEqual(points, [1.0, 0.0])

    def test_a_start_near_the_cycle_is_pulled_into_it(self) -> None:
        """From 0.1 the same cubic does not find its root, -1.7693, either."""
        f, slope = lambda x: x**3 - 2 * x + 2, lambda x: 3 * x**2 - 2
        with self.assertRaises(CycleError):
            newton(f, slope, 0.1)
        self.assertAlmostEqual(newton(f, slope, -2.0).root, -1.7692923542386314)

    def test_it_diverges_from_too_far_away(self) -> None:
        """For atan the steps overshoot more and more beyond |x| = 1.3917, and shrink below it."""

        def slope(x):
            return 1 / (1 + x * x)

        self.assertAlmostEqual(newton(math.atan, slope, 1.39).root, 0)
        with self.assertRaisesRegex(DivergedError, "infinity"):
            newton(math.atan, slope, 1.40)

    def test_leaving_the_domain_is_reported(self) -> None:
        """From 3, the tangent of log leads to a negative number, which has no logarithm."""
        with self.assertRaisesRegex(DivergedError, "left the points"):
            newton(math.log, lambda x: 1 / x, 3.0)

    def test_a_double_root_costs_half_of_the_digits(self) -> None:
        """Near 1, x^2 - 2x + 1 is rounding for |x - 1| below about 1e-8, and so is the answer."""
        run = newton(lambda x: x * x - 2 * x + 1, lambda x: 2 * x - 2, 1.9)
        self.assertEqual(run.residual, 0)
        self.assertTrue(1e-9 < abs(run.root - 1) < 1e-7)
        self.assertGreater(run.iterations, 25)


class Secant(unittest.TestCase):
    def test_the_first_steps_for_the_square_root_of_two(self) -> None:
        """From 1 and 2: 4/3, then 7/5."""
        points = [step.x for step in secant(square, 1.0, 2.0).steps]
        self.assertAlmostEqual(points[0], 4 / 3, places=14)
        self.assertAlmostEqual(points[1], 7 / 5, places=14)

    def test_the_duck(self) -> None:
        self.assertAlmostEqual(secant(duck, 0.0, 1.0).root, DUCK_DEPTH, places=14)

    def test_a_horizontal_secant_stops_it(self) -> None:
        """x^2 - 2 has the same value at -1 and at 1."""
        with self.assertRaisesRegex(ZeroDerivativeError, "horizontal"):
            secant(square, -1.0, 1.0)

    def test_equal_points_are_refused(self) -> None:
        with self.assertRaises(InvalidInputError):
            secant(square, 1.0, 1.0)


class Properties(unittest.TestCase):
    def test_the_three_methods_agree_on_random_cubics(self) -> None:
        """s x^3 + x + c grows everywhere, so it has one root, and each method must find it."""
        rng = np.random.default_rng(110)
        for _ in range(200):
            s, c = rng.uniform(0.1, 3), rng.uniform(-5, 5)
            root = float(rng.uniform(-2, 2))
            c = -(s * root**3 + root)

            def f(x, s=s, c=c):
                return s * x**3 + x + c

            def slope(x, s=s):
                return 3 * s * x**2 + 1

            for run in (
                bisection(f, -3.0, 3.0),
                newton(f, slope, 0.5),
                secant(f, 0.0, 1.0),
            ):
                self.assertLess(abs(run.root - root), 2e-12, msg=(s, c, run.method))


if __name__ == "__main__":
    unittest.main()
