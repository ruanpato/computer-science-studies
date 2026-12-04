"""The decompositions: worked by hand, against the parts that made a series, and against statsmodels."""

import unittest
import warnings

import numpy as np
from statsmodels.nonparametric.smoothers_lowess import lowess
from statsmodels.tsa.seasonal import MSTL, STL, seasonal_decompose

from timeseries.decomposition import bisquare, classical, loess, mstl, stl


def made(
    n: int, periods: tuple[int, ...], noise: float, seed: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A series, its line and its cycles, each of which adds up to zero."""
    rng = np.random.default_rng(seed)
    steps = np.arange(n)
    trend = 50.0 + 0.03 * steps
    figures = [rng.normal(0.0, 5.0, period) for period in periods]
    cycles = np.array([(figure - figure.mean())[steps % len(figure)] for figure in figures])
    return trend + cycles.sum(axis=0) + rng.normal(0.0, noise, n), trend, cycles


class ByHand(unittest.TestCase):
    def test_a_line_plus_a_cycle_of_three_comes_apart_exactly(self):
        y = np.arange(9.0) + np.tile([1.0, 0.0, -1.0], 3)
        parts = classical(y, 3)
        np.testing.assert_allclose(parts.trend[1:-1], np.arange(1.0, 8.0))
        self.assertTrue(np.isnan(parts.trend[[0, -1]]).all())
        np.testing.assert_allclose(parts.seasonal[0], np.tile([1.0, 0.0, -1.0], 3), atol=1e-12)
        np.testing.assert_allclose(parts.remainder[1:-1], 0.0, atol=1e-12)

    def test_an_even_period_counts_the_two_ends_of_its_window_as_halves(self):
        parts = classical(np.array([8.0, 0.0, 4.0, 0.0, 16.0, 0.0, 4.0, 0.0]), 4)
        self.assertAlmostEqual(parts.trend[2], (8 / 2 + 0 + 4 + 0 + 16 / 2) / 4)

    def test_a_local_line_follows_a_line_and_goes_on_past_its_ends(self):
        y = 3.0 + 2.0 * np.arange(20.0)
        np.testing.assert_allclose(loess(y, 7, at=np.arange(-1, 21)), 3.0 + 2.0 * np.arange(-1, 21))

    def test_a_remainder_past_six_medians_weighs_nothing(self):
        weights = bisquare(np.array([0.0, 1.0, -1.0, 1.0, 100.0]))
        self.assertEqual((weights[0], weights[4]), (1.0, 0.0))
        self.assertAlmostEqual(weights[1], (1 - (1 / 6) ** 2) ** 2)


class KnownParts(unittest.TestCase):
    def test_stl_finds_the_trend_and_the_cycle_that_made_the_series(self):
        y, trend, cycles = made(480, (24,), 0.3, 1)
        parts = stl(y, 24, 35)
        self.assertLess(np.abs(parts.trend - trend).max(), 0.3)
        self.assertLess(np.sqrt(np.mean((parts.seasonal[0] - cycles[0]) ** 2)), 0.2)

    def test_mstl_tells_a_day_from_a_week(self):
        y, _, cycles = made(1344, (24, 168), 0.3, 2)
        # A weekly figure can hold a daily one: the daily part of it belongs to the day.
        shared = cycles[1].reshape(-1, 24)[:7].mean(axis=0)
        cycles[0] += np.tile(shared, 56)
        cycles[1] -= np.tile(shared, 56)
        parts = mstl(y, (24, 168))
        for row in range(2):
            self.assertLess(np.sqrt(np.mean((parts.seasonal[row] - cycles[row]) ** 2)), 0.5)

    def test_the_robust_fit_leaves_one_wild_hour_in_the_remainder(self):
        y, trend, _ = made(480, (24,), 0.3, 3)
        y[240] += 200.0
        plain, robust = stl(y, 24), stl(y, 24, robust=True)
        self.assertGreater(robust.remainder[240], 195.0)
        self.assertLess(plain.remainder[240], 170.0)
        others = np.arange(480) != 240
        self.assertLess(np.abs(robust.trend - trend)[others].max(), 0.5)

    def test_the_parts_add_up_to_the_series_and_the_strength_says_which_cycle_is_there(self):
        y, _, _ = made(700, (7,), 0.2, 4)
        parts = stl(y, 7)
        np.testing.assert_allclose(parts.trend + parts.seasonal[0] + parts.remainder, y)
        self.assertGreater(parts.strength(0), 0.99)
        noise = np.random.default_rng(5).normal(size=700)
        self.assertLess(classical(noise, 7).strength(0), 0.1)


class AgainstStatsmodels(unittest.TestCase):
    def test_classical_is_seasonal_decompose(self):
        for n, period in ((60, 5), (200, 7), (203, 12), (500, 24)):
            with self.subTest(n=n, period=period):
                y, _, _ = made(n, (period,), 1.0, n)
                ours, theirs = classical(y, period), seasonal_decompose(y, period=period)
                np.testing.assert_allclose(ours.trend, theirs.trend, rtol=1e-10)
                np.testing.assert_allclose(ours.seasonal[0], theirs.seasonal, atol=1e-10)

    def test_loess_is_lowess_where_its_window_is_whole(self):
        y, _, _ = made(101, (10,), 1.0, 7)
        # lowess takes the nearest values too, with the same weights, and no robustness in `it=0`.
        theirs = lowess(y, np.arange(101.0), frac=21 / 101, it=0, return_sorted=False)
        np.testing.assert_allclose(loess(y, 21), theirs, rtol=1e-6)

    def test_stl_is_the_stl_of_the_library(self):
        for n, period in ((200, 7), (203, 12), (500, 24), (340, 168)):
            for span in (7, 13):
                for robust in (False, True):
                    with self.subTest(n=n, period=period, span=span, robust=robust):
                        y, _, _ = made(n, (period,), 1.0, n)
                        y[n // 3] += 40.0
                        ours = stl(y, period, span, robust)
                        theirs = STL(y, period=period, seasonal=span, robust=robust).fit()
                        np.testing.assert_allclose(ours.trend, theirs.trend, atol=1e-7)
                        np.testing.assert_allclose(ours.seasonal[0], theirs.seasonal, atol=1e-7)

    def test_mstl_is_the_mstl_of_the_library(self):
        y, _, _ = made(1000, (24, 168), 1.0, 8)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            theirs = MSTL(y, periods=(24, 168)).fit()
        ours = mstl(y, (24, 168))
        np.testing.assert_allclose(ours.trend, theirs.trend, atol=1e-7)
        np.testing.assert_allclose(ours.seasonal, np.asarray(theirs.seasonal).T, atol=1e-7)


class Refused(unittest.TestCase):
    def test_what_cannot_be_taken_apart_says_why(self):
        cases = (
            (lambda: classical(np.ones(10), 6), "needs 12 values"),
            (lambda: classical(np.array([1.0, np.nan] * 10), 4), "missing values"),
            (lambda: classical(np.ones(10), 1), "2 or more"),
            (lambda: stl(np.ones(100), 7, 8), "odd number"),
        )
        for call, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                call()


if __name__ == "__main__":
    unittest.main()
