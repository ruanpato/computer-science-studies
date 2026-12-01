"""The normal equation and Ridge in closed form, on examples small enough to work out by hand."""

import unittest

import numpy as np
from linear_algebra import LinearAlgebraError

from regression.closed_form import (
    LinearModel,
    centre,
    normal_equation,
    ridge,
    ridge_path,
)


class NormalEquationTest(unittest.TestCase):
    def test_three_points_on_a_line_give_slope_and_intercept_exactly(self):
        """(0, 1), (1, 3), (2, 5) lie on y = 2x + 1, so both methods return w = 2 and b = 1."""
        X = np.array([[0.0], [1.0], [2.0]])
        y = np.array([1.0, 3.0, 5.0])
        for method in ("cholesky", "qr"):
            model = normal_equation(X, y, method)
            np.testing.assert_allclose(model.coef_, [2.0], atol=1e-14)
            self.assertAlmostEqual(model.intercept_, 1.0, places=14)

    def test_four_points_worked_by_hand(self):
        """x = 0, 1, 2, 3 and y = 1, 2, 2, 4: w = sum xc yc / sum xc^2 = 4.5 / 5 = 0.9, b = 2.25 - 0.9 1.5."""
        X = np.array([[0.0], [1.0], [2.0], [3.0]])
        y = np.array([1.0, 2.0, 2.0, 4.0])
        model = normal_equation(X, y)
        self.assertAlmostEqual(model.coef_[0], 0.9, places=14)
        self.assertAlmostEqual(model.intercept_, 0.9, places=14)

    def test_residual_is_orthogonal_to_every_column_and_sums_to_zero(self):
        """The normal equations say X^T r = 0; the intercept adds sum r = 0."""
        rng = np.random.default_rng(4)
        X = rng.standard_normal((40, 3))
        y = rng.standard_normal(40)
        r = normal_equation(X, y, "qr").predict(X) - y
        np.testing.assert_allclose(X.T @ r, 0.0, atol=1e-12)
        self.assertAlmostEqual(float(r.sum()), 0.0, places=12)

    def test_qr_survives_nearly_equal_columns_where_cholesky_breaks(self):
        """Two columns that differ by 1e-9: kappa(X) is about 1e9 and kappa(X^T X) about 1e18, past what
        Cholesky can take, while QR still finds the coefficients to about 1e-6."""
        rng = np.random.default_rng(1)
        t = rng.standard_normal(30)
        X = np.column_stack([t, t + 1e-9 * rng.standard_normal(30)])
        y = X @ np.array([1.0, 1.0]) + 3.0
        np.testing.assert_allclose(
            normal_equation(X, y, "qr").coef_, [1.0, 1.0], atol=1e-5
        )
        try:
            cholesky = normal_equation(X, y, "cholesky").coef_
        except LinearAlgebraError:
            return
        self.assertGreater(float(np.max(np.abs(cholesky - 1.0))), 1e-3)

    def test_unknown_method_is_refused(self):
        with self.assertRaisesRegex(ValueError, "cholesky"):
            normal_equation(np.eye(3), np.ones(3), "svd")


class RidgeTest(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(8)
        self.X = rng.standard_normal((25, 4))
        self.y = self.X @ np.array([2.0, -1.0, 0.5, 0.0]) + rng.standard_normal(25)

    def test_one_feature_by_hand(self):
        """With one feature, w = sum xc yc / (sum xc^2 + alpha): 4.5 / (5 + 1) = 0.75 for the four points."""
        X = np.array([[0.0], [1.0], [2.0], [3.0]])
        y = np.array([1.0, 2.0, 2.0, 4.0])
        model = ridge(X, y, 1.0)
        self.assertAlmostEqual(model.coef_[0], 0.75, places=14)
        self.assertAlmostEqual(model.intercept_, 2.25 - 0.75 * 1.5, places=14)

    def test_alpha_zero_is_least_squares(self):
        np.testing.assert_allclose(
            ridge(self.X, self.y, 0.0).coef_, normal_equation(self.X, self.y).coef_
        )

    def test_cholesky_and_the_tall_qr_system_agree(self):
        for alpha in (0.1, 3.0, 100.0):
            np.testing.assert_allclose(
                ridge(self.X, self.y, alpha).coef_,
                ridge(self.X, self.y, alpha, "qr").coef_,
                atol=1e-12,
            )

    def test_the_gradient_of_the_ridge_objective_is_zero_at_the_solution(self):
        """d/dw (||X w + b - y||^2 + alpha ||w||^2) = 2 X^T r + 2 alpha w = 0."""
        alpha = 4.0
        model = ridge(self.X, self.y, alpha)
        r = model.predict(self.X) - self.y
        np.testing.assert_allclose(self.X.T @ r + alpha * model.coef_, 0.0, atol=1e-11)

    def test_the_intercept_is_not_penalised(self):
        """Shifting y by a constant moves only b, whatever alpha is."""
        a = ridge(self.X, self.y, 50.0)
        b = ridge(self.X, self.y + 1000.0, 50.0)
        np.testing.assert_allclose(a.coef_, b.coef_, atol=1e-10)
        self.assertAlmostEqual(b.intercept_ - a.intercept_, 1000.0, places=9)

    def test_the_path_shrinks_the_norm_as_alpha_grows(self):
        coefs = ridge_path(self.X, self.y, np.logspace(-2, 4, 13))
        norms = np.linalg.norm(coefs, axis=1)
        self.assertTrue(np.all(np.diff(norms) < 0))

    def test_negative_alpha_is_refused(self):
        with self.assertRaisesRegex(ValueError, "alpha"):
            ridge(self.X, self.y, -1.0)


class ModelTest(unittest.TestCase):
    def test_predict_and_centre(self):
        model = LinearModel(np.array([2.0, -1.0]), 0.5)
        np.testing.assert_allclose(model.predict([[1.0, 1.0], [0.0, 2.0]]), [1.5, -1.5])
        Xc, yc, x_mean, y_mean = centre(np.array([[1.0], [3.0]]), np.array([2.0, 6.0]))
        np.testing.assert_allclose(Xc.ravel(), [-1.0, 1.0])
        np.testing.assert_allclose(yc, [-2.0, 2.0])
        self.assertEqual((x_mean[0], y_mean), (2.0, 4.0))


if __name__ == "__main__":
    unittest.main()
