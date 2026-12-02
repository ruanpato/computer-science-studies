"""The Poisson process: gaps, counts and waits against theory."""

import unittest
from collections.abc import Callable

import numpy as np

from markov import poisson
from markov.cli import poisson_comparisons
from markov.compare import LIMIT

Maker = Callable[[float, float, np.random.Generator], np.ndarray]


def p_values(rng: np.random.Generator, maker: Maker) -> tuple[float, float]:
    """The Kolmogorov-Smirnov test of the gaps and the chi-square test of the hourly counts of one process."""
    times = maker(3.0, 800.0, rng)
    gaps = np.sort(np.diff(times, prepend=0.0))
    distance = poisson.ks_distance(poisson.exponential_cdf(3.0, gaps))
    by_count = np.bincount(poisson.counts(times, 800.0, 1.0))
    seen, expected = poisson.grouped(by_count, 3.0)
    tail = poisson.chi_square_tail(poisson.chi_square(seen, expected), len(seen) - 1)
    return poisson.ks_p_value(distance, len(gaps)), tail


class Process(unittest.TestCase):
    def test_gaps_counts_and_waits_agree_with_theory(self) -> None:
        """Three rates with a fixed seed: every quantity of the report within 4.5 standard errors."""
        rng = np.random.default_rng(2026)
        for rate, hours, width in ((4, 1000, 1.0), (0.5, 4000, 3.0), (60, 50, 0.1)):
            comparisons, _, _ = poisson_comparisons(rate, hours, width, rng)
            for one in comparisons:
                self.assertLessEqual(one.distance, LIMIT, one.name)

    def test_the_standard_errors_are_the_spread_of_many_processes(self) -> None:
        """300 processes: the squared distances average 1 for each quantity, within 4.5 sqrt(2 / 300) = 0.37."""
        rng = np.random.default_rng(10)
        squares = []
        for _ in range(300):
            comparisons, _, _ = poisson_comparisons(4.0, 250.0, 1.0, rng)
            squares.append([one.distance**2 for one in comparisons])
        np.testing.assert_allclose(np.mean(squares, axis=0), 1.0, atol=0.37)

    def test_both_ways_of_making_the_process_pass_the_tests_of_fit(self) -> None:
        """200 processes made gap by gap and 200 thrown on the line: their p values are uniform, so about one in ten
        is below 0.1, and 4.5 standard errors are 0.095."""
        for maker in (poisson.arrivals, poisson.scattered):
            rng = np.random.default_rng(11)
            found = np.array([p_values(rng, maker) for _ in range(200)])
            np.testing.assert_allclose((found < 0.1).mean(axis=0), 0.1, atol=0.095)

    def test_regular_arrivals_fail_both_tests(self) -> None:
        """One arrival every 20 minutes sharp has the right rate and is not a Poisson process."""

        def regular(rate: float, duration: float, _: np.random.Generator) -> np.ndarray:
            return np.arange(0.5, rate * duration) / rate

        self.assertLess(max(p_values(np.random.default_rng(1), regular)), 1e-12)

    def test_arrivals_are_in_order_and_inside(self) -> None:
        rng = np.random.default_rng(12)
        for rate in (0.01, 1.0, 300.0):
            times = poisson.arrivals(rate, 10.0, rng)
            self.assertTrue((np.diff(times) > 0).all())
            self.assertTrue(((times > 0) & (times <= 10)).all())


class Pieces(unittest.TestCase):
    def test_counts_use_whole_windows_only(self) -> None:
        times = np.array([0.1, 0.2, 1.5, 2.9, 3.1])
        self.assertEqual(poisson.counts(times, 3.4, 1.0).tolist(), [2, 1, 1])
        self.assertEqual(poisson.counts(times, 3.3, 1.1).tolist(), [2, 1, 2])
        with self.assertRaisesRegex(ValueError, "must be wider than 0"):
            poisson.counts(times, 3.0, 4.0)

    def test_grouped_tails_keep_the_totals(self) -> None:
        observed = np.array([2, 7, 15, 22, 24, 16, 8, 4, 1, 0, 1])
        seen, expected = poisson.grouped(observed, 4.0)
        self.assertEqual(seen.sum(), observed.sum())
        self.assertAlmostEqual(expected.sum(), observed.sum())
        self.assertGreaterEqual(expected.min(), 5)

    def test_waits_by_hand(self) -> None:
        wait, around = poisson.waits(np.array([1.0, 4.0, 5.0]), np.array([2.0, 4.5]))
        np.testing.assert_allclose(wait, [2.0, 0.5])
        np.testing.assert_allclose(around, [3.0, 1.0])

    def test_wrong_rates_are_refused(self) -> None:
        for rate, duration, message in ((0, 1, "rate"), (1, -1, "duration")):
            with self.assertRaisesRegex(ValueError, f"the {message} must be above 0"):
                poisson.arrivals(rate, duration, np.random.default_rng(1))


if __name__ == "__main__":
    unittest.main()
