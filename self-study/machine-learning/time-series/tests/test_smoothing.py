"""Holt-Winters: one step by hand, against statsmodels, and its intervals against a simulation."""

import unittest
import warnings

import numpy as np
import pandas as pd
from statsmodels.tsa.exponential_smoothing.ets import ETSModel
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from timeseries.smoothing import HoltWinters, error_growth, fit, forecast, smooth, starting_state


def series(n: int = 300, period: int = 12, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    steps = np.arange(n)
    return 100 + 0.1 * steps + 10 * np.sin(2 * np.pi * steps / period) + rng.normal(0, 2, n).cumsum() * 0.3


def library(y: np.ndarray, period: int) -> ExponentialSmoothing:
    level, slope, season = starting_state(y, period)
    return ExponentialSmoothing(
        y,
        trend="add",
        seasonal="add",
        seasonal_periods=period,
        initialization_method="known",
        initial_level=level,
        initial_trend=slope,
        initial_seasonal=np.array(season),
    )


class ByHand(unittest.TestCase):
    def test_one_value_moves_the_level_the_slope_and_its_own_season(self):
        model = HoltWinters(0.5, 0.2, 0.1, level=10.0, slope=1.0, season=(2.0, -2.0))
        end, errors = smooth(np.array([17.0]), model)
        # Expected 10 + 1 + 2 = 13, so the error is 4.
        self.assertEqual(errors.tolist(), [4.0])
        self.assertAlmostEqual(end.level, 11 + 0.5 * 4)
        self.assertAlmostEqual(end.slope, 1 + 0.5 * 0.2 * 4)
        np.testing.assert_allclose(end.season, (-2.0, 2.0 + 0.1 * 4))
        # The next value is of the season that did not move.
        self.assertAlmostEqual(forecast(end, 2).mean[0], 13 + 1.4 - 2.0)
        self.assertAlmostEqual(forecast(end, 2).mean[1], 13 + 2.8 + 2.4)

    def test_a_perfect_series_starts_in_its_own_state_and_is_never_wrong(self):
        y = 5.0 + 2.0 * np.arange(1, 25) + np.tile([3.0, -1.0, -2.0], 8)
        level, slope, season = starting_state(y, 3)
        self.assertAlmostEqual(level, 5.0)
        self.assertAlmostEqual(slope, 2.0)
        np.testing.assert_allclose(season, (3.0, -1.0, -2.0))
        _, errors = smooth(y, HoltWinters(0.4, 0.3, 0.2, level, slope, season))
        np.testing.assert_allclose(errors, 0.0, atol=1e-12)


class AgainstStatsmodels(unittest.TestCase):
    def test_the_recursions_give_the_values_of_the_library(self):
        for period in (4, 12, 24):
            for weights in ((0.3, 0.1, 0.2), (0.9, 0.5, 0.05), (0.05, 0.9, 0.8)):
                with self.subTest(period=period, weights=weights):
                    y = series(period=period, seed=period)
                    theirs = library(y, period).fit(
                        smoothing_level=weights[0],
                        smoothing_trend=weights[1],
                        smoothing_seasonal=weights[2],
                        optimized=False,
                    )
                    end, errors = smooth(y, HoltWinters(*weights, *starting_state(y, period)))
                    np.testing.assert_allclose(y - errors, theirs.fittedvalues, rtol=1e-9, atol=1e-6)
                    # ExponentialSmoothing of statsmodels 0.15.0 uses, at the steps that are multiples of the
                    # period, the season as it was before the last value; the next test covers them.
                    steps = np.arange(1, 41) % period != 0
                    said = forecast(end, 40).mean
                    np.testing.assert_allclose(said[steps], theirs.forecast(40)[steps], rtol=1e-9, atol=1e-6)

    def test_the_search_is_as_good_as_that_of_the_library(self):
        for seed in range(4):
            with self.subTest(seed=seed):
                y = series(seed=seed)
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    theirs = library(y, 12).fit()
                self.assertLess(fit(y, 12).sigma ** 2 * len(y), theirs.sse * 1.01)

    def test_the_forecasts_and_their_intervals_are_those_of_the_state_space_model(self):
        y = series()
        alpha, beta, gamma = 0.4, 0.2, 0.15
        level, slope, season = starting_state(y, 12)
        # ETS counts the slope with the product of alpha and beta.
        model = ETSModel(
            pd.Series(y),
            error="add",
            trend="add",
            seasonal="add",
            seasonal_periods=12,
            initialization_method="known",
            initial_level=level,
            initial_trend=slope,
            initial_seasonal=np.array(season),
        )
        theirs = model.smooth(np.array([alpha, alpha * beta, gamma]))
        np.testing.assert_allclose(
            theirs.forecast(36),
            forecast(smooth(y, HoltWinters(alpha, beta, gamma, level, slope, season))[0], 36).mean,
            rtol=1e-9,
        )
        table = theirs.get_prediction(start=len(y), end=len(y) + 35).summary_frame(alpha=0.2)
        end, errors = smooth(y, HoltWinters(alpha, beta, gamma, level, slope, season))
        sigma = float(np.sqrt(theirs.mse))
        self.assertAlmostEqual(sigma, float(np.sqrt(np.mean(errors**2))), places=9)
        low, high = forecast(
            HoltWinters(alpha, beta, gamma, end.level, end.slope, end.season, sigma), 36
        ).interval(0.8)
        np.testing.assert_allclose(low, table["pi_lower"], rtol=1e-6)
        np.testing.assert_allclose(high, table["pi_upper"], rtol=1e-6)


class Intervals(unittest.TestCase):
    def test_the_error_grows_as_in_a_simulation(self):
        model = HoltWinters(0.3, 0.1, 0.2, 50.0, 0.5, (1.0, -2.0, 1.0), 2.0)
        rng = np.random.default_rng(11)
        ends = np.empty((20_000, 8))
        for path in range(len(ends)):
            level, slope, season = model.level, model.slope, list(model.season)
            for step, shock in enumerate(rng.normal(0.0, model.sigma, 8).tolist()):
                ends[path, step] = level + slope + season[step % 3] + shock
                level += slope + 0.3 * shock
                slope += 0.03 * shock
                season[step % 3] += 0.2 * shock
        np.testing.assert_allclose(ends.std(axis=0), model.sigma * error_growth(model, 8), rtol=0.03)
        np.testing.assert_allclose(ends.mean(axis=0), forecast(model, 8).mean, atol=0.15)


if __name__ == "__main__":
    unittest.main()
