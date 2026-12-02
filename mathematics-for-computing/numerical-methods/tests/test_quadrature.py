"""The trapezoid and Simpson rules: what each is exact for, its order, and the integrands that break it."""

import math
import unittest
from itertools import pairwise

import numpy as np

from numerical_methods import (
    InvalidInputError,
    UndefinedValueError,
    doubling_estimate,
    simpson,
    trapezoid,
)


class Rules(unittest.TestCase):
    def test_by_hand(self) -> None:
        """x^2 on [0, 2] with two panels: 0/2 + 1 + 4/2 = 3 by trapezoids, (0 + 4 + 4)/3 = 8/3 by Simpson."""
        self.assertEqual(trapezoid(lambda x: x * x, 0, 2, 2), 3)
        self.assertAlmostEqual(simpson(lambda x: x * x, 0, 2, 2), 8 / 3, places=15)

    def test_the_degree_each_rule_is_exact_for(self) -> None:
        """Trapezoids are exact up to degree 1, and Simpson up to 3 although it fits parabolas."""
        for degree in range(6):
            exact = (2 ** (degree + 1) - (-1) ** (degree + 1)) / (degree + 1)
            for rule, last in ((trapezoid, 1), (simpson, 3)):
                value = rule(lambda x, d=degree: x**d, -1, 2, 4)
                error = abs(value - exact)
                if degree <= last:
                    self.assertLess(error, 1e-14, msg=(rule, degree))
                else:
                    self.assertGreater(error, 1e-3, msg=(rule, degree))

    def test_simpson_is_two_trapezoids(self) -> None:
        """S = (4 T(2n) - T(n)) / 3: the h^2 of two trapezoid sums cancels."""
        coarse, fine = (trapezoid(np.exp, 0, 1, n) for n in (8, 16))
        self.assertAlmostEqual(
            simpson(np.exp, 0, 1, 16), (4 * fine - coarse) / 3, places=14
        )

    def test_turning_the_interval_around_changes_the_sign(self) -> None:
        for rule in (trapezoid, simpson):
            self.assertAlmostEqual(rule(np.exp, 1, 0, 8), -rule(np.exp, 0, 1, 8))
            self.assertEqual(rule(np.exp, 1, 1, 8), 0)

    def test_a_constant_function_may_return_one_number(self) -> None:
        self.assertEqual(trapezoid(lambda _: 3, 0, 2, 5), 6)
        self.assertAlmostEqual(simpson(lambda _: 3, 0, 2, 6), 6)

    def test_the_error_is_within_its_bound(self) -> None:
        """(b - a) h^2 max|f''| / 12 and (b - a) h^4 max|f''''| / 180, with e as both maxima."""
        exact = math.expm1(1)
        for n in (2, 4, 10, 50):
            h = 1 / n
            for rule, bound in (
                (trapezoid, h**2 / 12 * math.e),
                (simpson, h**4 / 180 * math.e),
            ):
                error = abs(rule(np.exp, 0, 1, n) - exact)
                self.assertTrue(bound / math.e - 1e-15 <= error <= bound, msg=(rule, n))

    def test_the_error_can_be_estimated_without_the_answer(self) -> None:
        """A third of the last change for trapezoids, a fifteenth for Simpson."""
        for rule, order in ((trapezoid, 2), (simpson, 4)):
            coarse, fine = (rule(np.exp, 0, 1, n) for n in (16, 32))
            error = math.expm1(1) - fine
            self.assertAlmostEqual(
                doubling_estimate(coarse, fine, order) / error, 1, places=2
            )

    def test_a_whole_period_is_integrated_with_very_few_panels(self) -> None:
        """For exp(cos x) over [0, 2 pi] twelve trapezoids already have 10 digits: the order is for other cases."""
        exact = 2 * math.pi * 1.2660658777520083  # 2 pi I_0(1)
        value = trapezoid(lambda x: np.exp(np.cos(x)), 0, 2 * math.pi, 12)
        self.assertLess(abs(value - exact), 1e-9)

    def test_single_precision_rounds_everything(self) -> None:
        """In 32 bits the error stops near 1e-7, however many the panels."""
        exact = math.expm1(1)
        for n in (2**12, 2**16):
            error = abs(simpson(np.exp, 0, 1, n, np.float32) - exact)
            self.assertTrue(1e-9 < error < 1e-6)


class Failures(unittest.TestCase):
    def test_simpson_refuses_an_odd_number_of_panels(self) -> None:
        with self.assertRaisesRegex(InvalidInputError, "even, not 5"):
            simpson(np.exp, 0, 1, 5)

    def test_a_singularity_at_a_node_is_named(self) -> None:
        """1/sqrt(x) has an integral over [0, 1], but these rules need its value at 0."""
        for rule in (trapezoid, simpson):
            with self.assertRaisesRegex(UndefinedValueError, "x = 0"):
                rule(lambda x: 1 / np.sqrt(x), 0, 1, 8)

    def test_a_singularity_between_the_nodes_goes_unseen(self) -> None:
        """1/(x - 1/3)^2 has no integral over [0, 1]; with 8 panels no node is on the pole, and a number comes
        out. More panels show it: the value grows instead of settling."""

        def f(x):
            return 1 / (x - 1 / 3) ** 2

        values = [simpson(f, 0, 1, 2**k) for k in range(3, 9)]
        self.assertTrue(all(b > 1.5 * a for a, b in pairwise(values)))

    def test_wrong_arguments_are_refused(self) -> None:
        with self.assertRaises(InvalidInputError):
            trapezoid(np.exp, 0, 1, 0)
        with self.assertRaisesRegex(InvalidInputError, "Change the variable"):
            trapezoid(lambda x: np.exp(-x), 0, math.inf, 8)


if __name__ == "__main__":
    unittest.main()
