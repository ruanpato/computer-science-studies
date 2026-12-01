"""Every solver against scikit-learn on fixed-seed data: the invented datasets always, Airfoil Self-Noise
when its file has been fetched."""

import unittest

import numpy as np
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.linear_model import lasso_path as sklearn_lasso_path

from regression.closed_form import normal_equation, ridge, ridge_path
from regression.data import MissingDatasetError, load
from regression.descent import Schedule, descend
from regression.experiments import compare, lasso_alphas, prepare, relative_gap
from regression.lasso import lasso, lasso_path

try:
    load("airfoil")
    HAVE_AIRFOIL = True
except MissingDatasetError:
    HAVE_AIRFOIL = False


class SyntheticTest(unittest.TestCase):
    """Random problems of several shapes and seeds, standardised or not."""

    def problems(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            n, d = (30, 3) if seed % 2 else (200, 7)
            X = rng.standard_normal((n, d)) * rng.uniform(0.5, 4.0, d) + rng.uniform(
                -5, 5, d
            )
            y = (
                X @ rng.standard_normal(d)
                + rng.uniform(-10, 10)
                + rng.standard_normal(n)
            )
            yield seed, X, y

    def test_least_squares_matches_linear_regression(self):
        for seed, X, y in self.problems():
            ref = LinearRegression().fit(X, y)
            for method in ("cholesky", "qr"):
                with self.subTest(seed=seed, method=method):
                    model = normal_equation(X, y, method)
                    self.assertLess(relative_gap(model.coef_, ref.coef_), 1e-10)
                    self.assertAlmostEqual(model.intercept_, ref.intercept_, places=8)

    def test_ridge_matches_ridge(self):
        for seed, X, y in self.problems():
            for alpha in (0.01, 1.0, 50.0):
                ref = Ridge(alpha=alpha).fit(X, y)
                for method in ("cholesky", "qr"):
                    with self.subTest(seed=seed, alpha=alpha, method=method):
                        model = ridge(X, y, alpha, method)
                        self.assertLess(relative_gap(model.coef_, ref.coef_), 1e-10)
                        self.assertAlmostEqual(
                            model.intercept_, ref.intercept_, places=8
                        )

    def test_ridge_path_matches_ridge_at_each_alpha(self):
        _, X, y = next(self.problems())
        alphas = np.logspace(-2, 3, 6)
        path = ridge_path(X, y, alphas)
        for row, alpha in zip(path, alphas, strict=True):
            np.testing.assert_allclose(
                row, Ridge(alpha=alpha).fit(X, y).coef_, atol=1e-10
            )

    def test_lasso_matches_lasso(self):
        for seed, X, y in self.problems():
            for alpha in (0.01, 0.2, 1.0):
                with self.subTest(seed=seed, alpha=alpha):
                    ref = Lasso(alpha=alpha, tol=1e-12, max_iter=1_000_000).fit(X, y)
                    model = lasso(X, y, alpha).model
                    self.assertLess(relative_gap(model.coef_, ref.coef_), 1e-8)
                    np.testing.assert_array_equal(model.coef_ == 0, ref.coef_ == 0)

    def test_lasso_path_matches_lasso_path(self):
        _, X, y = next(self.problems())
        alphas = lasso_alphas(X, y, 15)
        ours = lasso_path(X, y, alphas)
        _, ref, _ = sklearn_lasso_path(
            X - X.mean(axis=0), y - y.mean(), alphas=alphas, tol=1e-12, max_iter=10**6
        )
        np.testing.assert_allclose(ours, ref.T, atol=1e-8)

    def test_descent_matches_linear_regression_on_standardised_data(self):
        for seed, X, y in self.problems():
            Xs = (X - X.mean(axis=0)) / X.std(axis=0)
            ref = LinearRegression().fit(Xs, y)
            with self.subTest(seed=seed, kind="batch"):
                self.assertLess(
                    relative_gap(descend(Xs, y).model.coef_, ref.coef_), 1e-8
                )
            with self.subTest(seed=seed, kind="stochastic"):
                run = descend(
                    Xs,
                    y,
                    batch_size=1,
                    epochs=80,
                    schedule=Schedule("inverse", decay=20.0),
                    average=True,
                )
                self.assertLess(relative_gap(run.model.coef_, ref.coef_), 2e-2)


class DatasetComparisonTest(unittest.TestCase):
    """The table of `compare`: each row within the tolerance of its kind, and the same test error."""

    def assert_rows(self, name: str) -> None:
        rows = compare(prepare(load(name), 2026))
        for row in rows:
            with self.subTest(dataset=name, solver=row.solver):
                stochastic = "mini-batch" in row.solver or "stochastic" in row.solver
                self.assertLess(row.coef_gap, 1e-2 if stochastic else 1e-6)
                self.assertLess(
                    abs(row.rmse_ours - row.rmse_reference), 1e-2 * row.rmse_reference
                )

    def test_ice_cream(self):
        self.assert_rows("ice-cream")

    def test_pumpkin_fair(self):
        self.assert_rows("pumpkin-fair")

    @unittest.skipUnless(
        HAVE_AIRFOIL,
        "Airfoil Self-Noise is not in data/: uv run tools/fetch_dataset.py airfoil-self-noise",
    )
    def test_airfoil(self):
        self.assert_rows("airfoil")


if __name__ == "__main__":
    unittest.main()
