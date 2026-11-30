"""Norms, condition numbers and the Hilbert matrices, against their exact inverses in integers."""

import unittest
from fractions import Fraction
from math import comb

import numpy as np

from linear_algebra.conditioning import (
    condition_number,
    digits_at_risk,
    error_bound,
    hilbert,
    hilbert_experiment,
    norm_1,
    norm_inf,
)
from linear_algebra.lu import inverse


def exact_hilbert_inverse(n: int) -> list[list[int]]:
    """(H^-1)_ij = (-1)^(i+j) (i+j-1) C(n+i-1, n-j) C(n+j-1, n-i) C(i+j-2, i-1)^2, counting from 1."""
    return [
        [
            (-1) ** (i + j)
            * (i + j - 1)
            * comb(n + i - 1, n - j)
            * comb(n + j - 1, n - i)
            * comb(i + j - 2, i - 1) ** 2
            for j in range(1, n + 1)
        ]
        for i in range(1, n + 1)
    ]


def exact_condition(n: int) -> Fraction:
    h = [[Fraction(1, i + j - 1) for j in range(1, n + 1)] for i in range(1, n + 1)]
    inv = exact_hilbert_inverse(n)
    norm_h = max(sum(abs(h[i][j]) for i in range(n)) for j in range(n))
    norm_inv = max(sum(abs(inv[i][j]) for i in range(n)) for j in range(n))
    return norm_h * norm_inv


class Norms(unittest.TestCase):
    def test_column_and_row_sums(self) -> None:
        a = [[1.0, -2.0], [3.0, 4.0]]
        self.assertEqual(norm_1(a), 6.0)
        self.assertEqual(norm_inf(a), 7.0)

    def test_the_identity_and_an_orthogonal_matrix(self) -> None:
        self.assertEqual(condition_number(np.eye(5)), 1.0)
        self.assertAlmostEqual(condition_number([[0.0, 1.0], [1.0, 0.0]], "inf"), 1.0)

    def test_a_singular_matrix_has_infinite_condition(self) -> None:
        self.assertEqual(condition_number([[1.0, 2.0], [2.0, 4.0]]), float("inf"))
        self.assertEqual(digits_at_risk(float("inf")), float("inf"))

    def test_the_wobbly_bridge(self) -> None:
        """kappa_1 = ||A||_1 ||A^-1||_1 = 2.0001 * 20001 for A = [[1, 1], [1, 1.0001]]."""
        a = [[1.0, 1.0], [1.0, 1.0001]]
        self.assertAlmostEqual(condition_number(a), 2.0001 * 20001, delta=1e-6)

    def test_an_unknown_norm_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "norm"):
            condition_number(np.eye(2), "2")


class Hilbert(unittest.TestCase):
    def test_the_entries(self) -> None:
        np.testing.assert_array_equal(hilbert(2), [[1.0, 0.5], [0.5, 1 / 3]])

    def test_the_inverse_matches_the_integer_formula(self) -> None:
        for n in range(1, 9):
            want = np.array(exact_hilbert_inverse(n), dtype=float)
            kappa = float(exact_condition(n))
            got = inverse(hilbert(n))
            self.assertLessEqual(
                float(np.max(np.abs(got - want)) / np.max(np.abs(want))),
                error_bound(kappa, n),
                msg=f"n = {n}",
            )

    def test_the_condition_number_matches_the_exact_one(self) -> None:
        for n in range(2, 10):
            want = float(exact_condition(n))
            self.assertAlmostEqual(
                condition_number(hilbert(n)) / want, 1.0, delta=1e-4, msg=n
            )

    def test_the_known_values_for_n_3_and_4(self) -> None:
        self.assertEqual(exact_condition(3), 748)
        self.assertEqual(exact_condition(4), 28375)

    def test_the_error_grows_with_kappa_but_stays_below_the_bound(self) -> None:
        rows = hilbert_experiment(list(range(2, 13)))
        for row in rows:
            self.assertLessEqual(
                row.error_elimination, error_bound(row.kappa, row.n), msg=row.n
            )
            self.assertLessEqual(
                row.error_numpy, error_bound(row.kappa, row.n), msg=row.n
            )
        self.assertLess(rows[0].error_elimination, 1e-14)
        self.assertGreater(rows[-1].error_elimination, 1e-6)


if __name__ == "__main__":
    unittest.main()
