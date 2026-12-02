"""The Lagrange and Newton forms: one polynomial two ways, its error, repeated nodes and Runge's phenomenon."""

import math
import unittest
from fractions import Fraction

import numpy as np

from numerical_methods import (
    InvalidInputError,
    RepeatedNodeError,
    chebyshev,
    divided_differences,
    equispaced,
    lagrange,
    lagrange_basis,
    lebesgue_constant,
    newton_polynomial,
)
from numerical_methods.problems import runge

NODES, VALUES = [0.0, 1.0, 3.0], [1.0, 3.0, 13.0]  # t^2 + t + 1


class Worked(unittest.TestCase):
    def test_the_lagrange_basis_by_hand(self) -> None:
        """At t = 2, through 0, 1 and 3: l = (-1/3, 1, 1/3), and p(2) = 7."""
        np.testing.assert_allclose(lagrange_basis(NODES, 2), [[-1 / 3, 1, 1 / 3]])
        np.testing.assert_allclose(lagrange(NODES, VALUES, 2), [7])

    def test_the_table_of_divided_differences_by_hand(self) -> None:
        """First differences 2 and 5, second difference (5 - 2) / 3 = 1."""
        table = divided_differences(NODES, VALUES)
        n = math.nan
        np.testing.assert_array_equal(table, [[1, 2, 1], [3, 5, n], [13, n, n]])

    def test_the_newton_form_by_hand(self) -> None:
        """1 + 2 t + t (t - 1) = t^2 + t + 1."""
        p = newton_polynomial(NODES, VALUES)
        np.testing.assert_array_equal(p.coefficients, [1, 2, 1])
        t = np.array([-2.0, 0.5, 2, 10])
        np.testing.assert_allclose(p(t), t * t + t + 1)

    def test_one_more_point_keeps_the_coefficients(self) -> None:
        """Adding (2, 9), two above the parabola, adds 2 / (2 * 1 * -1) = -1 and changes nothing else."""
        p = newton_polynomial(NODES, VALUES).add(2.0, 9.0)
        np.testing.assert_array_equal(p.coefficients, [1, 2, 1, -1])
        whole = newton_polynomial([*NODES, 2.0], [*VALUES, 9.0])
        np.testing.assert_allclose(p.coefficients, whole.coefficients)

    def test_one_node_is_a_constant(self) -> None:
        np.testing.assert_array_equal(lagrange([5], [3], [0, 9]), [3, 3])
        np.testing.assert_array_equal(
            newton_polynomial([5], [3])(np.zeros(2)), [3.0, 3.0]
        )


class Failures(unittest.TestCase):
    def test_a_repeated_node_is_refused_by_both_forms(self) -> None:
        """The message names the two nodes, also when they are not neighbours."""
        for build in (
            divided_differences,
            newton_polynomial,
            lambda x, y: lagrange(x, y, 0),
        ):
            with self.assertRaisesRegex(RepeatedNodeError, "Nodes 1 and 3 are both 2"):
                build([2, 1, 2], [0, 1, 5])
        with self.assertRaises(RepeatedNodeError):
            newton_polynomial(NODES, VALUES).add(3.0, 1.0)

    def test_wrong_shapes_and_infinite_values_are_refused(self) -> None:
        for nodes, values in (
            ([], []),
            ([1, 2], [1]),
            ([[1, 2]], [[1, 2]]),
            ([1, math.inf], [1, 2]),
            ([1, 2], [1, math.nan]),
        ):
            with self.assertRaises(InvalidInputError):
                newton_polynomial(nodes, values)


class Behaviour(unittest.TestCase):
    def test_runge_equally_spaced_nodes_get_worse(self) -> None:
        """On 1 / (1 + 25 t^2) the error grows with the nodes, and at the ends; Chebyshev nodes bring it down."""
        t = np.linspace(-1, 1, 2001)
        worst = {}
        for place in (equispaced, chebyshev):
            for n in (11, 21, 31):
                x = place(-1, 1, n)
                errors = np.abs(lagrange(x, runge(x), t) - runge(t))
                worst[place, n] = float(np.max(errors))
                if place is equispaced:
                    self.assertGreater(abs(t[np.argmax(errors)]), 0.9)
        self.assertGreater(worst[equispaced, 21], 20 * worst[equispaced, 11])
        self.assertGreater(worst[equispaced, 31], 20 * worst[equispaced, 21])
        self.assertLess(worst[chebyshev, 21], 0.2 * worst[chebyshev, 11])
        self.assertLess(worst[chebyshev, 31], 0.2 * worst[chebyshev, 21])

    def test_the_lebesgue_constants(self) -> None:
        """Three equally spaced nodes give 5/4; at 30 nodes it is millions, against about 3 for Chebyshev."""
        t = np.linspace(-1, 1, 2001)
        self.assertAlmostEqual(lebesgue_constant([-1, 0, 1], t), 1.25, places=12)
        self.assertGreater(lebesgue_constant(equispaced(-1, 1, 30), t), 1e6)
        # a known bound for Chebyshev nodes: 2/pi log(n) + 1
        for n in (5, 10, 30, 60):
            bound = 2 / math.pi * math.log(n) + 1
            self.assertLess(lebesgue_constant(chebyshev(-1, 1, n), t), bound)

    def test_the_error_formula(self) -> None:
        """|exp(t) - p(t)| is between the smallest and the largest exp, times prod |t - x_i| / n!."""
        x = equispaced(0, 1, 4)
        t = np.linspace(0.01, 0.99, 50)
        t = t[np.min(np.abs(t[:, None] - x), axis=1) > 1e-3]
        errors = np.abs(np.exp(t) - newton_polynomial(x, np.exp(x))(t))
        product = np.abs(np.prod(t[:, None] - x, axis=1)) / math.factorial(4)
        self.assertTrue(np.all(errors >= 0.999 * product))
        self.assertTrue(np.all(errors <= 1.001 * math.e * product))

    def test_chebyshev_nodes_are_the_roots_of_the_polynomial(self) -> None:
        """cos(n arccos x) is 0 at each of them, and they move with the interval."""
        x = chebyshev(-1, 1, 7)
        np.testing.assert_allclose(np.cos(7 * np.arccos(x)), 0, atol=1e-13)
        self.assertTrue(np.all(np.diff(x) > 0))
        np.testing.assert_allclose(chebyshev(2, 6, 7), 4 + 2 * x)


class Properties(unittest.TestCase):
    def test_the_two_forms_are_the_same_polynomial(self) -> None:
        """On random nodes both reproduce a polynomial of degree n - 1, also in exact fractions."""
        rng = np.random.default_rng(3)
        for _ in range(100):
            n = int(rng.integers(1, 8))
            nodes = rng.choice(np.arange(-8, 9), n, replace=False)
            coefficients = rng.integers(-5, 6, n)

            def p(t, coefficients=coefficients):
                total = 0
                for c in reversed(coefficients):
                    total = total * t + int(c)
                return total

            values = [p(int(x)) for x in nodes]
            t = Fraction(int(rng.integers(-40, 41)), 7)
            exact = float(p(t))
            scale = max(1.0, *(abs(v) for v in values)) * 1e3
            self.assertLess(
                abs(lagrange(nodes, values, float(t))[0] - exact), 1e-12 * scale
            )
            newton = newton_polynomial(nodes, values)
            self.assertLess(abs(float(newton(float(t))) - exact), 1e-12 * scale)

    def test_the_basis_adds_up_to_one(self) -> None:
        """The polynomial through equal values is the constant, so the l_i add up to 1 everywhere."""
        rng = np.random.default_rng(4)
        for n in range(1, 12):
            nodes = np.cumsum(rng.uniform(0.2, 1, n))
            t = np.linspace(nodes[0], nodes[-1], 33)
            np.testing.assert_allclose(
                lagrange_basis(nodes, t).sum(axis=1), 1, atol=1e-9
            )


if __name__ == "__main__":
    unittest.main()
