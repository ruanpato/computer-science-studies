"""Platt scaling and isotonic regression: by hand, by recovery of a known curve, and by their properties."""

import unittest

import numpy as np

from classifiers.calibration import (
    CalibratedClassifier,
    IsotonicCalibration,
    PlattScaling,
    pool_adjacent_violators,
)
from classifiers.logistic import LogisticRegression, sigmoid


class PoolAdjacentViolators(unittest.TestCase):
    def test_two_violations_pooled_by_hand(self) -> None:
        # 3 > 2 and 4 > 3 break the order; each pair becomes its mean.
        fitted = pool_adjacent_violators(np.array([1.0, 3, 2, 4, 3, 5]), np.ones(6))
        np.testing.assert_allclose(fitted, [1, 2.5, 2.5, 3.5, 3.5, 5])

    def test_a_violation_that_spreads_backwards(self) -> None:
        # 4, 5 then 0: pooling 5 and 0 gives 2.5, below 4, so all three pool to 3.
        fitted = pool_adjacent_violators(np.array([4.0, 5, 0]), np.ones(3))
        np.testing.assert_allclose(fitted, [3, 3, 3])

    def test_weights_pull_the_pooled_mean(self) -> None:
        fitted = pool_adjacent_violators(np.array([1.0, 0.0]), np.array([3.0, 1.0]))
        np.testing.assert_allclose(fitted, [0.75, 0.75])

    def test_the_fit_is_non_decreasing_and_keeps_the_weighted_sum(self) -> None:
        rng = np.random.default_rng(3)
        y, w = rng.random(200), rng.random(200) + 0.1
        fitted = pool_adjacent_violators(y, w)
        self.assertTrue(np.all(np.diff(fitted) >= -1e-12))
        self.assertAlmostEqual(float(w @ fitted), float(w @ y))


class Isotonic(unittest.TestCase):
    def test_tied_scores_become_one_point_and_outside_values_are_clipped(self) -> None:
        model = IsotonicCalibration().fit([0.1, 0.1, 0.5, 0.9], [0, 1, 0, 1])
        np.testing.assert_allclose(model.x_, [0.1, 0.5, 0.9])
        # The tie at 0.1 is one point of mean 1/2 and weight 2; with the 0 at 0.5 it pools to 1/3.
        np.testing.assert_allclose(model.y_, [1 / 3, 1 / 3, 1.0])
        np.testing.assert_allclose(model.predict([-5.0, 0.7, 5.0]), [1 / 3, 2 / 3, 1.0])


class Platt(unittest.TestCase):
    def test_recovers_a_known_sigmoid(self) -> None:
        rng = np.random.default_rng(11)
        f = rng.normal(0.0, 2.0, 20000)
        y = rng.random(20000) < sigmoid(-(-1.5 * f + 0.3))
        model = PlattScaling().fit(f, y)
        self.assertAlmostEqual(model.a_, -1.5, delta=0.08)
        self.assertAlmostEqual(model.b_, 0.3, delta=0.08)

    def test_a_perfect_separation_still_gives_a_finite_slope(self) -> None:
        model = PlattScaling().fit([-2.0, -1.0, 1.0, 2.0], [0, 0, 1, 1])
        self.assertTrue(np.isfinite(model.a_) and model.a_ < 0)
        p = model.predict([-2.0, 2.0])
        self.assertTrue(0 < p[0] < 0.5 < p[1] < 1)


class Calibrated(unittest.TestCase):
    def test_calibrated_probabilities_rise_with_the_score(self) -> None:
        rng = np.random.default_rng(2)
        X = rng.standard_normal((300, 2))
        y = (X[:, 0] + 0.5 * rng.standard_normal(300) > 0).astype(int)
        base = LogisticRegression().fit(X[:200], y[:200])
        order = np.argsort(base.decision_function(X[200:]))
        for method in ("platt", "isotonic"):
            p = (
                CalibratedClassifier(base, method)
                .fit(X[200:], y[200:])
                .predict_proba(X[200:])[:, 1]
            )
            self.assertTrue(np.all(np.diff(p[order]) >= -1e-12), method)

    def test_an_unknown_method_is_refused(self) -> None:
        base = LogisticRegression().fit(np.array([[0.0], [1.0]]), [0, 1])
        with self.assertRaises(ValueError):
            CalibratedClassifier(base, "temperature").fit(
                np.array([[0.0], [1.0]]), [0, 1]
            )


if __name__ == "__main__":
    unittest.main()
