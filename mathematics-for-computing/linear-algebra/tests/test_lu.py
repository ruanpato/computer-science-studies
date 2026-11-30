"""LU with partial pivoting: the factors, the determinant, the inverse, and singular matrices."""

import unittest
from fractions import Fraction
from itertools import permutations

import numpy as np

from linear_algebra.errors import SingularMatrixError
from linear_algebra.lu import determinant, inverse, lu_decompose, solve


def exact_determinant(a: list[list[int]]) -> int:
    """The Leibniz formula: a sum over the n! permutations, exact for small integer matrices."""
    n = len(a)
    total = 0
    for perm in permutations(range(n)):
        inversions = sum(perm[i] > perm[j] for i in range(n) for j in range(i + 1, n))
        product = 1
        for i in range(n):
            product *= a[i][perm[i]]
        total += -product if inversions % 2 else product
    return total


VAULT = [[1, 2, -1, 4], [2, 4, 3, 1], [-3, -1, 2, 5], [4, 1, 0, -2]]


class Factors(unittest.TestCase):
    def test_the_goblin_vault_factors(self) -> None:
        factors = lu_decompose(VAULT)
        self.assertEqual(factors.perm.tolist(), [3, 1, 0, 2])
        self.assertEqual(factors.swaps, 2)
        np.testing.assert_allclose(
            factors.permutation @ np.array(VAULT),
            factors.lower @ factors.upper,
            atol=1e-14,
        )
        np.testing.assert_allclose(np.diag(factors.lower), 1.0)
        np.testing.assert_allclose(np.triu(factors.lower, 1), 0.0)
        np.testing.assert_allclose(np.tril(factors.upper, -1), 0.0)
        self.assertEqual(factors.upper[0, 0], 4.0)

    def test_the_permutation_matrix_is_orthogonal(self) -> None:
        p = lu_decompose(VAULT).permutation
        np.testing.assert_array_equal(p @ p.T, np.eye(4))

    def test_a_one_by_one_matrix(self) -> None:
        factors = lu_decompose([[5.0]])
        self.assertEqual(factors.determinant(), 5.0)
        np.testing.assert_allclose(factors.solve([10.0]), [2.0])


class Determinant(unittest.TestCase):
    def test_the_vault_determinant_is_minus_236(self) -> None:
        self.assertEqual(exact_determinant(VAULT), -236)
        self.assertAlmostEqual(determinant(VAULT), -236.0, places=10)

    def test_integer_matrices_match_the_leibniz_formula(self) -> None:
        rng = np.random.default_rng(5)
        for n in range(1, 6):
            for _ in range(30):
                a = rng.integers(-5, 6, (n, n))
                want = exact_determinant(a.tolist())
                self.assertAlmostEqual(
                    determinant(a), want, delta=1e-9 * max(1, abs(want))
                )

    def test_each_swap_changes_the_sign(self) -> None:
        self.assertEqual(determinant([[0, 1], [1, 0]]), -1.0)
        self.assertEqual(determinant([[0, 0, 1], [0, 1, 0], [1, 0, 0]]), -1.0)
        self.assertEqual(determinant([[0, 1, 0], [0, 0, 1], [1, 0, 0]]), 1.0)

    def test_a_singular_matrix_has_determinant_zero(self) -> None:
        self.assertEqual(determinant([[1, 2], [2, 4]]), 0.0)
        self.assertEqual(determinant(np.zeros((3, 3))), 0.0)


class Inverse(unittest.TestCase):
    def test_the_inverse_of_the_vault_in_fractions(self) -> None:
        got = inverse(VAULT)
        np.testing.assert_allclose(got @ np.array(VAULT), np.eye(4), atol=1e-14)
        # the cofactor of entry (1, 1) is -9, so (A^-1)_11 = -9 / -236
        self.assertAlmostEqual(got[0, 0], float(Fraction(-9, -236)), places=14)

    def test_solve_and_inverse_refuse_a_singular_matrix(self) -> None:
        with self.assertRaises(SingularMatrixError):
            solve([[1, 2], [2, 4]], [1, 2])
        with self.assertRaises(SingularMatrixError):
            inverse([[1, 2, 3], [4, 5, 6], [0, 0, 0]])

    def test_solve_with_several_right_sides(self) -> None:
        a = np.array(VAULT, dtype=float)
        x = np.arange(12.0).reshape(4, 3)
        np.testing.assert_allclose(solve(a, a @ x), x, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
