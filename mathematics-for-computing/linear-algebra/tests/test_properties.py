"""Properties that must hold for every input, checked on hundreds of random matrices of random sizes.

Each test draws its matrices from its own seed, so a failure is reproduced by running it again; the
message names the trial and the size.
"""

import unittest

import numpy as np

from linear_algebra.cholesky import cholesky
from linear_algebra.eigen import inverse_iteration, power_method
from linear_algebra.elimination import gaussian_elimination
from linear_algebra.least_squares import lstsq_qr
from linear_algebra.lu import determinant, inverse, lu_decompose, solve
from linear_algebra.qr import qr_decompose

TRIALS = 200
EPS = np.finfo(float).eps


def matrices(seed: int, trials: int = TRIALS, largest: int = 12):
    rng = np.random.default_rng(seed)
    for trial in range(trials):
        n = int(rng.integers(1, largest + 1))
        yield trial, n, rng


class Properties(unittest.TestCase):
    def test_lu_reproduces_the_permuted_matrix(self) -> None:
        """P A = L U, L unit lower triangular with |l_ij| <= 1, U upper triangular, for any square A."""
        for trial, n, rng in matrices(1):
            a = rng.standard_normal((n, n)) * 10.0 ** rng.integers(-3, 4)
            f = lu_decompose(a)
            scale = np.max(np.abs(a))
            self.assertLessEqual(
                np.max(np.abs(f.lower @ f.upper - a[f.perm])),
                10 * n * EPS * scale,
                msg=(trial, n),
            )
            self.assertTrue(np.all(np.abs(f.lower) <= 1.0), msg=(trial, n))
            np.testing.assert_array_equal(np.diag(f.lower), 1.0)
            np.testing.assert_array_equal(np.triu(f.lower, 1), 0.0)
            np.testing.assert_array_equal(np.tril(f.upper, -1), 0.0)
            self.assertEqual(sorted(f.perm.tolist()), list(range(n)))

    def test_lu_of_a_singular_matrix_still_reproduces_it(self) -> None:
        for trial, n, rng in matrices(2, 50):
            a = rng.standard_normal((n, n))
            a[:, -1] = a[:, 0]  # two equal columns
            f = lu_decompose(a)
            np.testing.assert_allclose(
                f.lower @ f.upper, a[f.perm], atol=1e-12, err_msg=str(trial)
            )

    def test_qr_has_orthonormal_columns_and_reproduces_a(self) -> None:
        """Q^T Q = I, R upper triangular and Q R = A, for any tall A."""
        for trial, n, rng in matrices(3):
            m = n + int(rng.integers(0, 6))
            a = rng.standard_normal((m, n))
            f = qr_decompose(a)
            np.testing.assert_allclose(
                f.q.T @ f.q, np.eye(n), atol=50 * m * EPS, err_msg=str(trial)
            )
            np.testing.assert_array_equal(np.tril(f.r, -1), 0.0)
            np.testing.assert_allclose(
                f.q @ f.r, a, atol=50 * m * EPS * np.max(np.abs(a))
            )

    def test_a_solution_has_a_small_residual(self) -> None:
        """||A x - b|| <= c n eps ||A|| ||x||: elimination with partial pivoting is backward stable."""
        for trial, n, rng in matrices(4):
            a, b = rng.standard_normal((n, n)), rng.standard_normal(n)
            for x in (gaussian_elimination(a, b), solve(a, b)):
                bound = 100 * n * EPS * np.max(np.abs(a)) * n * np.max(np.abs(x))
                self.assertLessEqual(np.max(np.abs(a @ x - b)), bound, msg=(trial, n))

    def test_the_determinant_is_multiplicative(self) -> None:
        """det(A B) = det(A) det(B), and det(A^T) = det(A)."""
        for trial, n, rng in matrices(5, largest=8):
            a, b = rng.standard_normal((n, n)), rng.standard_normal((n, n))
            product = determinant(a) * determinant(b)
            self.assertAlmostEqual(
                determinant(a @ b),
                product,
                delta=1e-9 * max(1, abs(product)),
                msg=trial,
            )
            self.assertAlmostEqual(
                determinant(a.T),
                determinant(a),
                delta=1e-9 * max(1, abs(determinant(a))),
            )

    def test_the_inverse_of_the_inverse_is_the_matrix(self) -> None:
        for trial, n, rng in matrices(6):
            a = rng.standard_normal((n, n)) + n * np.eye(n)
            np.testing.assert_allclose(
                inverse(inverse(a)), a, rtol=0, atol=1e-10 * n, err_msg=str(trial)
            )
            np.testing.assert_allclose(
                a @ inverse(a), np.eye(n), atol=1e-12 * n, err_msg=str(trial)
            )

    def test_least_squares_leaves_a_residual_orthogonal_to_the_columns(self) -> None:
        """A^T (b - A x) = 0 characterises the least-squares solution."""
        for trial, n, rng in matrices(7):
            m = n + int(rng.integers(1, 10))
            a, b = rng.standard_normal((m, n)), rng.standard_normal(m)
            residual = b - a @ lstsq_qr(a, b)
            self.assertLess(np.max(np.abs(a.T @ residual)), 1e-10, msg=(trial, n))

    def test_cholesky_reproduces_a_positive_definite_matrix(self) -> None:
        for trial, n, rng in matrices(8):
            g = rng.standard_normal((n, n))
            a = g @ g.T + 0.1 * np.eye(n)
            lower = cholesky(a)
            self.assertTrue(np.all(np.diag(lower) > 0))
            np.testing.assert_allclose(
                lower @ lower.T, a, atol=1e-12 * np.max(np.abs(a)), err_msg=str(trial)
            )

    def test_the_power_method_returns_an_eigenpair(self) -> None:
        """A v = lambda v for the returned pair, with |v| = 1, for symmetric matrices with a clear top."""
        for trial, n, rng in matrices(9, 100):
            q, _ = np.linalg.qr(rng.standard_normal((n, n)))
            values = np.concatenate([[2.0], rng.uniform(-1.5, 1.5, n - 1)])
            a = q @ np.diag(values) @ q.T
            pair = power_method(a)
            self.assertAlmostEqual(float(pair.vector @ pair.vector), 1.0, places=12)
            self.assertLessEqual(
                np.linalg.norm(a @ pair.vector - pair.value * pair.vector), 1e-9 * 2
            )
            self.assertAlmostEqual(pair.value, 2.0, places=8, msg=(trial, n))

    def test_inverse_iteration_returns_the_eigenvalue_nearest_the_shift(self) -> None:
        for trial, n, rng in matrices(10, 100):
            values = np.sort(rng.uniform(-10, 10, n))
            if n > 1 and np.min(np.diff(values)) < 0.5:
                continue
            q, _ = np.linalg.qr(rng.standard_normal((n, n)))
            a = q @ np.diag(values) @ q.T
            target = values[int(rng.integers(0, n))]
            pair = inverse_iteration(a, target + 0.1)
            self.assertAlmostEqual(pair.value, target, places=8, msg=(trial, n))


if __name__ == "__main__":
    unittest.main()
