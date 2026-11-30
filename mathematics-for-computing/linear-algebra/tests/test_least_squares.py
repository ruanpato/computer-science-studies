"""QR by Householder, Cholesky, and least squares by the normal equations and by QR."""

import unittest

import numpy as np

from linear_algebra.cholesky import cholesky, cholesky_solve
from linear_algebra.conditioning import lauchli
from linear_algebra.errors import (
    NotPositiveDefiniteError,
    RankDeficientError,
    ShapeError,
)
from linear_algebra.least_squares import (
    evaluate_polynomial,
    fit_polynomial,
    lstsq_normal,
    lstsq_qr,
    vandermonde,
)
from linear_algebra.qr import householder_vector, qr_decompose

SNAIL_T = np.arange(11.0)
SNAIL_Y = np.array([2.1, 5.0, 8.4, 11.1, 14.6, 17.3, 20.9, 23.6, 27.2, 29.8, 33.4])


class Householder(unittest.TestCase):
    def test_the_reflection_sends_x_to_a_multiple_of_e1(self) -> None:
        x = np.array([3.0, 4.0, 0.0])
        v, alpha = householder_vector(x)
        self.assertEqual(alpha, -5.0)
        reflected = x - 2 * v * (v @ x)
        np.testing.assert_allclose(reflected, [-5.0, 0.0, 0.0], atol=1e-15)
        self.assertAlmostEqual(float(v @ v), 1.0, places=15)

    def test_a_zero_column_needs_no_reflection(self) -> None:
        self.assertIsNone(householder_vector(np.zeros(3)))


class QR(unittest.TestCase):
    def test_a_three_by_two_example(self) -> None:
        a = np.array([[3.0, 1.0], [4.0, 2.0], [0.0, 2.0]])
        factors = qr_decompose(a)
        self.assertEqual(factors.q.shape, (3, 2))
        self.assertAlmostEqual(abs(factors.r[0, 0]), 5.0, places=14)
        np.testing.assert_allclose(factors.q @ factors.r, a, atol=1e-14)
        np.testing.assert_allclose(factors.q.T @ factors.q, np.eye(2), atol=1e-15)

    def test_the_complete_form_is_square_and_orthogonal(self) -> None:
        a = np.random.default_rng(3).standard_normal((6, 3))
        factors = qr_decompose(a, mode="complete")
        self.assertEqual(factors.q.shape, (6, 6))
        np.testing.assert_allclose(factors.q.T @ factors.q, np.eye(6), atol=1e-14)
        np.testing.assert_allclose(factors.q @ factors.r, a, atol=1e-14)
        np.testing.assert_allclose(factors.r[3:], 0.0)

    def test_a_wide_matrix_is_refused(self) -> None:
        with self.assertRaisesRegex(ShapeError, "transpose"):
            qr_decompose(np.ones((2, 3)))


class Cholesky(unittest.TestCase):
    def test_a_known_factor(self) -> None:
        lower = np.array([[2.0, 0.0, 0.0], [1.0, 3.0, 0.0], [-1.0, 2.0, 1.0]])
        a = lower @ lower.T
        np.testing.assert_allclose(cholesky(a), lower, atol=1e-14)
        x = np.array([1.0, -1.0, 2.0])
        np.testing.assert_allclose(cholesky_solve(cholesky(a), a @ x), x, atol=1e-13)

    def test_matrices_that_are_not_positive_definite_are_refused(self) -> None:
        with self.assertRaises(NotPositiveDefiniteError):
            cholesky([[1.0, 2.0], [2.0, 1.0]])
        with self.assertRaises(NotPositiveDefiniteError):
            cholesky([[0.0, 0.0], [0.0, 1.0]])
        with self.assertRaisesRegex(ShapeError, "symmetric"):
            cholesky([[2.0, 1.0], [0.0, 2.0]])


class LeastSquares(unittest.TestCase):
    def test_points_on_a_line_are_fitted_exactly(self) -> None:
        t = np.array([0.0, 1.0, 2.0, 3.0])
        y = 2.0 - 0.5 * t
        for method in ("qr", "normal"):
            np.testing.assert_allclose(
                fit_polynomial(t, y, 1, method), [2.0, -0.5], atol=1e-14
            )

    def test_the_residual_is_orthogonal_to_the_columns(self) -> None:
        a = vandermonde(SNAIL_T, 2)
        for solver in (lstsq_qr, lstsq_normal):
            residual = SNAIL_Y - a @ solver(a, SNAIL_Y)
            np.testing.assert_allclose(a.T @ residual, 0.0, atol=1e-11)

    def test_the_snail_line_in_closed_form(self) -> None:
        """The slope of a line fit is cov(t, y) / var(t), and it passes through the means."""
        tc, yc = SNAIL_T - SNAIL_T.mean(), SNAIL_Y - SNAIL_Y.mean()
        slope = (tc @ yc) / (tc @ tc)
        want = [SNAIL_Y.mean() - slope * SNAIL_T.mean(), slope]
        np.testing.assert_allclose(
            fit_polynomial(SNAIL_T, SNAIL_Y, 1), want, rtol=1e-13
        )
        np.testing.assert_allclose(
            fit_polynomial(SNAIL_T, SNAIL_Y, 1, "normal"), want, rtol=1e-13
        )

    def test_a_square_system_gives_the_solution(self) -> None:
        a = np.array([[2.0, 1.0], [1.0, 3.0]])
        np.testing.assert_allclose(lstsq_qr(a, [3.0, 5.0]), [0.8, 1.4], atol=1e-14)

    def test_lauchli_breaks_the_normal_equations_but_not_qr(self) -> None:
        a = lauchli(1e-8)
        b = a @ np.ones(2)
        with self.assertRaises(NotPositiveDefiniteError):
            lstsq_normal(a, b)
        np.testing.assert_allclose(lstsq_qr(a, b), [1.0, 1.0], atol=1e-7)

    def test_dependent_columns_are_refused(self) -> None:
        a = np.array([[1.0, 2.0], [2.0, 4.0], [3.0, 6.0]])
        with self.assertRaisesRegex(RankDeficientError, "column 2"):
            lstsq_qr(a, [1.0, 2.0, 3.0])

    def test_more_unknowns_than_equations_are_refused(self) -> None:
        with self.assertRaisesRegex(ShapeError, "at least as many rows"):
            lstsq_qr(np.ones((2, 3)), [1.0, 2.0])
        with self.assertRaisesRegex(ShapeError, "degree"):
            vandermonde([1.0, 2.0], -1)
        with self.assertRaisesRegex(ShapeError, "method"):
            fit_polynomial([1.0, 2.0], [1.0, 2.0], 1, "svd")

    def test_horner_evaluates_the_polynomial(self) -> None:
        np.testing.assert_allclose(
            evaluate_polynomial(np.array([1.0, -2.0, 3.0]), [0.0, 1.0, 2.0]),
            [1.0, 2.0, 9.0],
        )


if __name__ == "__main__":
    unittest.main()
