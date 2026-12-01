"""Lasso by coordinate descent: the soft threshold, alpha_max, the optimality conditions and the duality gap."""

import unittest

import numpy as np

from regression.closed_form import centre, normal_equation
from regression.lasso import (
    alpha_max,
    duality_gap,
    lasso,
    lasso_path,
    objective,
    soft_threshold,
)


def data(seed: int = 2, n: int = 80, d: int = 6):
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((n, d))
    y = X @ np.array([3.0, 0.0, -2.0, 0.0, 0.5, 0.0])[:d] + rng.standard_normal(n)
    return X, y


class SoftThresholdTest(unittest.TestCase):
    def test_values(self):
        self.assertEqual(soft_threshold(3.0, 1.0), 2.0)
        self.assertEqual(soft_threshold(-3.0, 1.0), -2.0)
        self.assertEqual(soft_threshold(0.5, 1.0), 0.0)
        self.assertEqual(soft_threshold(-1.0, 1.0), 0.0)


class LassoTest(unittest.TestCase):
    def test_one_feature_by_hand(self):
        """x = 0, 1, 2, 3 and y = 1, 2, 2, 4: rho = 4.5/4, z = 5/4, so w = (1.125 - alpha) / 1.25."""
        X = np.array([[0.0], [1.0], [2.0], [3.0]])
        y = np.array([1.0, 2.0, 2.0, 4.0])
        self.assertAlmostEqual(lasso(X, y, 0.5).model.coef_[0], 0.5, places=12)
        self.assertEqual(lasso(X, y, 1.2).model.coef_[0], 0.0)

    def test_alpha_max_switches_every_coefficient_off_and_just_below_one_on(self):
        X, y = data()
        top = alpha_max(X, y)
        self.assertTrue(np.all(lasso(X, y, top).model.coef_ == 0))
        self.assertEqual(int(np.count_nonzero(lasso(X, y, 0.99 * top).model.coef_)), 1)

    def test_alpha_zero_is_least_squares(self):
        X, y = data()
        np.testing.assert_allclose(
            lasso(X, y, 0.0).model.coef_, normal_equation(X, y).coef_, atol=1e-8
        )

    def test_optimality_conditions(self):
        """At the minimum, 1/n x_j^T r = alpha sign(w_j) where w_j != 0, and |1/n x_j^T r| <= alpha where
        w_j = 0 (the subgradient of |w_j| is [-1, 1] there)."""
        X, y = data()
        alpha = 0.3
        run = lasso(X, y, alpha)
        Xc, yc, _, _ = centre(X, y)
        w = run.model.coef_
        correlation = Xc.T @ (yc - Xc @ w) / len(y)
        on = w != 0
        self.assertTrue(on.any() and (~on).any())
        np.testing.assert_allclose(correlation[on], alpha * np.sign(w[on]), atol=1e-9)
        self.assertTrue(np.all(np.abs(correlation[~on]) <= alpha + 1e-12))

    def test_duality_gap_is_positive_away_from_the_minimum_and_vanishes_at_it(self):
        X, y = data()
        Xc, yc, _, _ = centre(X, y)
        run = lasso(X, y, 0.3)
        self.assertTrue(run.converged)
        self.assertLess(duality_gap(Xc, yc, run.model.coef_, 0.3), 1e-10)
        self.assertGreater(duality_gap(Xc, yc, np.zeros(6), 0.3), 0.1)

    def test_no_small_move_lowers_the_objective(self):
        X, y = data()
        Xc, yc, _, _ = centre(X, y)
        w = lasso(X, y, 0.3).model.coef_
        best = objective(Xc, yc, w, 0.3)
        rng = np.random.default_rng(0)
        for _ in range(50):
            self.assertGreaterEqual(
                objective(Xc, yc, w + 1e-4 * rng.standard_normal(6), 0.3), best - 1e-15
            )

    def test_orthogonal_columns_give_the_soft_threshold_of_least_squares(self):
        """With X^T X / n = I, each coordinate is independent: w_lasso = S(w_ols, alpha)."""
        rng = np.random.default_rng(6)
        A = rng.standard_normal((64, 4))
        q, _ = np.linalg.qr(
            A - A.mean(axis=0)
        )  # centred columns, so each column of q sums to 0
        X = 8.0 * q
        y = X @ np.array([1.0, -0.2, 0.6, 0.05]) + 0.1 * rng.standard_normal(64)
        ols = normal_equation(X, y).coef_
        np.testing.assert_allclose(
            lasso(X, y, 0.25).model.coef_,
            [soft_threshold(v, 0.25) for v in ols],
            atol=1e-6,
        )

    def test_path_with_warm_starts_equals_cold_runs(self):
        X, y = data()
        alphas = alpha_max(X, y) * np.logspace(0, -2, 8)
        path = lasso_path(X, y, alphas)
        for i, a in enumerate(alphas):
            np.testing.assert_allclose(
                path[i], lasso(X, y, float(a)).model.coef_, atol=1e-8
            )

    def test_negative_alpha_is_refused(self):
        X, y = data()
        with self.assertRaisesRegex(ValueError, "alpha"):
            lasso(X, y, -0.1)


if __name__ == "__main__":
    unittest.main()
