"""Gradient descent: the gradient against finite differences, the step 1/L, the schedules and convergence."""

import unittest

import numpy as np

from regression.closed_form import normal_equation, ridge
from regression.descent import (
    Schedule,
    default_rate,
    descend,
    loss_and_gradient,
    smoothness,
    with_ones,
)
from regression.gradient_check import check, numerical_gradient, relative_error


def data(seed: int = 3, n: int = 120, d: int = 4):
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((n, d))
    y = X @ rng.standard_normal(d) + 2.0 + 0.3 * rng.standard_normal(n)
    return X, y


class GradientTest(unittest.TestCase):
    def test_gradient_matches_finite_differences(self):
        """At random points, with and without Ridge and on a mini-batch, the error is below 1e-6."""
        for seed in range(5):
            self.assertLess(check(seed), 1e-6)
            self.assertLess(check(seed, alpha=2.5), 1e-6)
            self.assertLess(check(seed, alpha=2.5, batch=9), 1e-6)

    def test_numerical_gradient_of_a_quadratic(self):
        """f(x) = x0^2 + 3 x0 x1 has gradient (2 x0 + 3 x1, 3 x0); central differences are exact for it."""
        grad = numerical_gradient(
            lambda v: v[0] ** 2 + 3 * v[0] * v[1], np.array([1.0, 2.0])
        )
        np.testing.assert_allclose(grad, [8.0, 3.0], atol=1e-8)
        self.assertEqual(relative_error(np.array([1.0]), np.array([1.0])), 0.0)

    def test_loss_by_hand(self):
        """w = 1, b = 0 on x = (1, 2), y = (2, 2): r = (-1, 0), J = 1/4, grad_w = -1/2, dJ/db = -1/2."""
        loss, gw, gb = loss_and_gradient(
            np.array([1.0]), 0.0, np.array([[1.0], [2.0]]), np.array([2.0, 2.0])
        )
        self.assertAlmostEqual(loss, 0.25)
        self.assertAlmostEqual(gw[0], -0.5)
        self.assertAlmostEqual(gb, -0.5)

    def test_mean_of_the_minibatch_gradients_is_the_full_gradient(self):
        """Over batches that cover every row once, the mean gradient equals that of the whole set."""
        X, y = data()
        w, b, alpha = np.array([0.3, -1.0, 2.0, 0.1]), 0.7, 5.0
        full = loss_and_gradient(w, b, X, y, alpha)[1]
        parts = [
            loss_and_gradient(w, b, X[k : k + 30], y[k : k + 30], alpha, len(y))[1]
            for k in range(0, 120, 30)
        ]
        np.testing.assert_allclose(np.mean(parts, axis=0), full, atol=1e-12)


class StepTest(unittest.TestCase):
    def test_smoothness_is_the_largest_eigenvalue_of_the_hessian(self):
        X, _ = data()
        tilde = with_ones(X)
        want = np.linalg.eigvalsh(tilde.T @ tilde / len(X)).max()
        self.assertAlmostEqual(smoothness(X), want, places=8)
        self.assertAlmostEqual(smoothness(X, 12.0), want + 12.0 / len(X), places=8)

    def test_default_rate_is_one_over_l_for_the_whole_batch_and_smaller_for_one_row(
        self,
    ):
        X, _ = data()
        self.assertAlmostEqual(default_rate(X, 0.0, len(X)), 1.0 / smoothness(X))
        self.assertLess(default_rate(X, 0.0, 1), default_rate(X, 0.0, len(X)))

    def test_schedules(self):
        self.assertEqual(Schedule().rate(0.5, 10.0), 0.5)
        self.assertAlmostEqual(Schedule("inverse", decay=4.0).rate(0.5, 4.0), 0.25)
        self.assertAlmostEqual(Schedule("exponential", decay=0.5).rate(0.8, 3.0), 0.1)

    def test_bad_schedules_are_refused(self):
        for kwargs in (
            {"kind": "cosine"},
            {"eta0": 0.0},
            {"kind": "inverse", "decay": 0.0},
            {"kind": "exponential", "decay": 1.5},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                Schedule(**kwargs)

    def test_bad_batch_and_epochs_are_refused(self):
        X, y = data()
        with self.assertRaisesRegex(ValueError, "batch size"):
            descend(X, y, batch_size=0)
        with self.assertRaisesRegex(ValueError, "epochs"):
            descend(X, y, epochs=0)


class ConvergenceTest(unittest.TestCase):
    def test_batch_descent_with_step_one_over_l_never_raises_the_loss(self):
        X, y = data()
        losses = np.array(descend(X, y, epochs=200, tol=0.0).losses)
        self.assertTrue(np.all(np.diff(losses) <= 1e-12 * losses[0]))

    def test_batch_descent_reaches_the_normal_equation(self):
        X, y = data()
        run = descend(X, y)
        self.assertTrue(run.converged)
        exact = normal_equation(X, y)
        np.testing.assert_allclose(run.model.coef_, exact.coef_, atol=1e-9)
        self.assertAlmostEqual(run.model.intercept_, exact.intercept_, places=9)

    def test_ridge_by_descent_reaches_the_closed_form(self):
        X, y = data()
        np.testing.assert_allclose(
            descend(X, y, alpha=30.0).model.coef_, ridge(X, y, 30.0).coef_, atol=1e-9
        )

    def test_too_large_a_step_diverges(self):
        """A step above 2/L makes the largest eigen-direction grow at every update."""
        X, y = data()
        run = descend(
            X, y, epochs=50, tol=0.0, schedule=Schedule(eta0=2.5 / smoothness(X))
        )
        self.assertGreater(run.losses[-1], run.losses[0])

    def test_stochastic_descent_with_averaging_gets_close(self):
        X, y = data()
        run = descend(
            X,
            y,
            batch_size=1,
            epochs=60,
            schedule=Schedule("inverse", decay=20.0),
            average=True,
        )
        np.testing.assert_allclose(
            run.model.coef_, normal_equation(X, y).coef_, atol=2e-2
        )
        self.assertEqual(run.updates, 60 * len(y))

    def test_the_seed_fixes_the_run(self):
        X, y = data()
        a = descend(X, y, batch_size=8, epochs=5, seed=4).model.coef_
        b = descend(X, y, batch_size=8, epochs=5, seed=4).model.coef_
        c = descend(X, y, batch_size=8, epochs=5, seed=5).model.coef_
        np.testing.assert_array_equal(a, b)
        self.assertFalse(np.array_equal(a, c))

    def test_target_stops_at_the_first_epoch_below_it(self):
        X, y = data()
        full = descend(X, y, epochs=100, tol=0.0).losses
        run = descend(X, y, epochs=100, tol=0.0, target=full[10])
        self.assertEqual(len(run.losses), 11)
        self.assertTrue(run.converged)


if __name__ == "__main__":
    unittest.main()
