"""Each routine against NumPy, the reference of this work, and the LU factors against SciPy, on random
well-conditioned matrices drawn from fixed seeds."""

import unittest

import numpy as np
from scipy import linalg as scipy_linalg

from linear_algebra.cholesky import cholesky
from linear_algebra.compare import (
    ROUTINES,
    compare_with_numpy,
    symmetric_with_gap,
    well_conditioned,
)
from linear_algebra.eigen import power_method, symmetric_eigenpairs
from linear_algebra.elimination import gaussian_elimination
from linear_algebra.least_squares import fit_polynomial, lstsq_normal, lstsq_qr
from linear_algebra.lu import determinant, inverse, lu_decompose, solve
from linear_algebra.qr import qr_decompose

SIZES = [1, 2, 3, 5, 8, 13, 21, 40]
TOLERANCE = 1e-10


def relative(got: np.ndarray, want: np.ndarray) -> float:
    return float(np.max(np.abs(got - want)) / max(float(np.max(np.abs(want))), 1e-300))


class AgainstNumPy(unittest.TestCase):
    def setUp(self) -> None:
        self.rng = np.random.default_rng(2026)

    def test_solve_by_elimination_and_by_lu(self) -> None:
        for n in SIZES:
            a, b = well_conditioned(self.rng, n), self.rng.standard_normal(n)
            want = np.linalg.solve(a, b)
            self.assertLess(
                relative(gaussian_elimination(a, b), want), TOLERANCE, msg=n
            )
            self.assertLess(relative(solve(a, b), want), TOLERANCE, msg=n)

    def test_determinant_and_inverse(self) -> None:
        for n in SIZES:
            a = well_conditioned(self.rng, n)
            self.assertLess(
                abs(determinant(a) - np.linalg.det(a)) / abs(np.linalg.det(a)),
                TOLERANCE,
                msg=n,
            )
            self.assertLess(relative(inverse(a), np.linalg.inv(a)), TOLERANCE, msg=n)

    def test_qr_up_to_the_signs_of_the_columns(self) -> None:
        for n in SIZES:
            a = self.rng.standard_normal((n + 4, n))
            mine = qr_decompose(a)
            q, r = np.linalg.qr(a)
            signs = np.sign(np.diag(mine.r)) * np.sign(np.diag(r))
            self.assertLess(relative(mine.q * signs, q), TOLERANCE, msg=n)
            self.assertLess(relative(mine.r * signs[:, None], r), TOLERANCE, msg=n)

    def test_least_squares_by_both_methods(self) -> None:
        for n in SIZES:
            a, b = (
                self.rng.standard_normal((2 * n + 5, n)),
                self.rng.standard_normal(2 * n + 5),
            )
            want = np.linalg.lstsq(a, b, rcond=None)[0]
            self.assertLess(relative(lstsq_qr(a, b), want), TOLERANCE, msg=n)
            self.assertLess(relative(lstsq_normal(a, b), want), TOLERANCE, msg=n)

    def test_polynomial_fits_against_polyfit(self) -> None:
        t = np.linspace(-1, 1, 30)
        y = np.cos(3 * t) + 0.1 * self.rng.standard_normal(30)
        for degree in range(6):
            want = np.polynomial.polynomial.polyfit(t, y, degree)
            self.assertLess(
                relative(fit_polynomial(t, y, degree), want), 1e-9, msg=degree
            )

    def test_cholesky_against_numpy(self) -> None:
        for n in SIZES:
            g = self.rng.standard_normal((n, n))
            a = g @ g.T + n * np.eye(n)
            self.assertLess(
                relative(cholesky(a), np.linalg.cholesky(a)), TOLERANCE, msg=n
            )

    def test_the_dominant_eigenpair_against_eig(self) -> None:
        for n in SIZES:
            a = symmetric_with_gap(self.rng, n)
            values, vectors = np.linalg.eigh(a)
            top = int(np.argmax(np.abs(values)))
            pair = power_method(a, tol=1e-13)
            self.assertLess(
                abs(pair.value - values[top]) / abs(values[top]), TOLERANCE, msg=n
            )
            want = vectors[:, top] * np.sign(vectors[:, top] @ pair.vector)
            self.assertLess(relative(pair.vector, want), 1e-8, msg=n)

    def test_the_dominant_eigenvalue_of_a_nonsymmetric_matrix(self) -> None:
        for n in SIZES:
            a = self.rng.random((n, n)) + np.eye(
                n
            )  # positive entries: a real, simple dominant eigenvalue
            values = np.linalg.eigvals(a)
            want = float(np.real(values[np.argmax(np.abs(values))]))
            self.assertLess(abs(power_method(a).value - want) / want, 1e-9, msg=n)

    def test_the_first_principal_components_against_eigh(self) -> None:
        for n in SIZES[2:]:
            data = self.rng.standard_normal((50, n)) * np.linspace(3, 1, n)
            covariance = np.cov(data, rowvar=False)
            values = np.linalg.eigvalsh(covariance)[::-1]
            pairs = symmetric_eigenpairs(covariance, 3)
            got = np.array([pair.value for pair in pairs])
            self.assertLess(relative(got, values[:3]), 1e-8, msg=n)

    def test_the_comparison_table_has_every_routine_and_passes(self) -> None:
        results = compare_with_numpy([2, 7], trials=3, seed=1)
        self.assertEqual([r.routine.name for r in results], [r.name for r in ROUTINES])
        for result in results:
            for n, value in result.worst.items():
                self.assertLess(value, 1e-9, msg=(result.routine.name, n))


class AgainstSciPy(unittest.TestCase):
    def test_lu_factors_match_scipy_linalg_lu(self) -> None:
        """SciPy returns A = P L U; with the same choice of pivot rows the factors are the same."""
        rng = np.random.default_rng(99)
        for n in SIZES:
            a = rng.standard_normal((n, n))
            p, lower, upper = scipy_linalg.lu(a)
            mine = lu_decompose(a)
            np.testing.assert_allclose(mine.permutation, p.T)
            self.assertLess(relative(mine.lower, lower), TOLERANCE, msg=n)
            self.assertLess(relative(mine.upper, upper), TOLERANCE, msg=n)


if __name__ == "__main__":
    unittest.main()
