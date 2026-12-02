"""The z test and the t test: their p-values against SciPy, and their errors and their power against the formulas."""

import math
import unittest

import numpy as np
from scipy import stats

from markov.compare import LIMIT
from montecarlo import intervals, testing
from montecarlo.distributions import Exponential, Normal


class Tests(unittest.TestCase):
    def test_against_scipy(self) -> None:
        """Statistic and p-value of both tests, with the three alternatives, on random samples."""
        rng = np.random.default_rng(1)
        names = {"two": "two-sided", "less": "less", "greater": "greater"}
        for size in (2, 10, 80):
            data = rng.normal(0.3, 2, size)
            for sides, name in names.items():
                theirs = stats.ttest_1samp(data, 0, alternative=name)
                found = testing.t_test(data, 0, sides)
                self.assertAlmostEqual(found.statistic, theirs.statistic, places=12)
                self.assertAlmostEqual(found.p_value, theirs.pvalue, places=12)
                z = data.mean() * math.sqrt(size) / 2
                tail = {"two": 2 * stats.norm.sf(abs(z)), "less": stats.norm.cdf(z)}
                expected = tail.get(sides, stats.norm.sf(z))
                found = testing.z_test(data, 0, 2, sides)
                self.assertAlmostEqual(found.statistic, z, places=12)
                self.assertAlmostEqual(found.p_value, expected, places=14)

    def test_a_test_and_its_interval_say_the_same(self) -> None:
        """A claim is rejected at 5% exactly when the 95% interval does not hold it: 300 samples and claims."""
        rng = np.random.default_rng(2)
        rejected = 0
        for _ in range(300):
            data = rng.normal(0, 1, 6)
            claim = float(rng.normal(0, 1))
            lower, upper = intervals.mean_t(data, 0, 0.95)
            verdict = testing.t_test(data, claim)
            self.assertEqual(verdict.p_value <= 0.05, not lower <= claim <= upper)
            rejected += verdict.p_value <= 0.05
        self.assertTrue(50 < rejected < 250)

    def test_a_sample_without_spread(self) -> None:
        """Three equal numbers are infinitely far from any other claim, and at no distance from their own."""
        data = np.array([5.0, 5.0, 5.0])
        self.assertEqual(testing.t_test(data, 5.0).p_value, 1)
        self.assertEqual(testing.t_test(data, 4.0).p_value, 0)
        self.assertEqual(testing.t_test(data, 4.0, "less").p_value, 1)
        self.assertEqual(testing.t_test(data, 4.0, "greater").p_value, 0)

    def test_what_is_refused(self) -> None:
        data = np.array([1.0, 2.0])
        cases = [
            (lambda: testing.t_test(data, 0, "both"), "use two, less, greater"),
            (lambda: testing.t_test(data[:1], 0), "a sample of 2 or more"),
            (lambda: testing.z_test(data, 0, -1), "sigma must be above 0, not -1"),
            (lambda: testing.critical("z", 5, 0), "alpha must be between 0 and 1"),
            (lambda: testing.needed_size(0, 0.8, 0.05), "a shift other than 0"),
            (
                lambda: testing.peeking([], 0.05, 10, np.random.default_rng(1)),
                "1 or more",
            ),
        ]
        for call, message in cases:
            with self.assertRaisesRegex(ValueError, message):
                call()


class Errors(unittest.TestCase):
    def test_a_true_claim(self) -> None:
        """40,000 samples of normal data: the z test and the t test reject alpha of them, and the z with the s of the sample
        rejects as many as the t says."""
        for size, alpha in ((2, 0.05), (5, 0.05), (5, 0.2), (30, 0.01)):
            rng = np.random.default_rng(size)
            for one in testing.rejections(Normal(), 0.0, size, alpha, 40_000, rng):
                self.assertLess(abs(one.share - one.expected), LIMIT * one.error, one)
        for one in (testing.z_power(7, 0, 0.05), testing.t_power(7, 0, 0.05)):
            self.assertAlmostEqual(one, 0.05, places=9)

    def test_a_false_claim(self) -> None:
        """The power, measured on 40,000 samples, for small and large shifts on both sides."""
        for size, shift in ((2, 1.0), (10, 0.2), (10, -0.8), (40, 0.5)):
            rng = np.random.default_rng(size)
            z, _, t = testing.rejections(Normal(), shift, size, 0.05, 40_000, rng)
            for one in (z, t):
                self.assertLess(abs(one.share - one.expected), LIMIT * one.error, one)

    def test_the_power_against_scipy(self) -> None:
        """The integral over the standard deviation of the sample against the noncentral t of SciPy."""
        for size in (2, 3, 10, 100):
            # SciPy has no number for 100 values and a shift of 1.
            for shift in (0.0, 0.3, 1.0 if size < 100 else 0.5):
                move = shift * math.sqrt(size)
                limit = stats.t.ppf(0.975, size - 1)
                theirs = stats.nct.sf(limit, size - 1, move)
                theirs += stats.nct.cdf(-limit, size - 1, move)
                found = testing.t_power(size, shift, 0.05)
                self.assertAlmostEqual(found, theirs, places=6)

    def test_the_size_that_is_needed(self) -> None:
        """One value fewer is not enough. Without the far tail the formula is ((1.96 + 0.8416) / shift)^2."""
        for shift in (0.05, 0.2, 0.5, 1.0, -0.5):
            size = testing.needed_size(shift, 0.8, 0.05)
            self.assertGreaterEqual(testing.z_power(size, shift, 0.05), 0.8)
            self.assertLess(testing.z_power(size - 1, shift, 0.05), 0.8)
            closed = ((stats.norm.ppf(0.975) + stats.norm.ppf(0.8)) / shift) ** 2
            self.assertEqual(size, math.ceil(closed))

    def test_lopsided_data(self) -> None:
        """Five exponential values: the t test at 5% rejects more than 10% of the true claims, and with 200 it is near 5%."""
        rng = np.random.default_rng(3)
        small = testing.rejections(Exponential(), 0.0, 5, 0.05, 20_000, rng)[2]
        large = testing.rejections(Exponential(), 0.0, 200, 0.05, 20_000, rng)[2]
        self.assertGreater(small.share, 0.10)
        self.assertLess(large.share, 0.06)

    def test_the_p_values_of_a_true_claim_are_uniform(self) -> None:
        values = testing.null_p_values(20, 40_000, np.random.default_rng(4))
        gap = stats.kstest(values, "uniform").statistic
        self.assertLess(gap, math.sqrt(-math.log(6.8e-6 / 2) / 2 / 40_000))


class Peeking(unittest.TestCase):
    def test_one_look_is_the_test(self) -> None:
        self.assertAlmostEqual(testing.exact_peeking(1, 0.05)[0], 0.05, places=6)

    def test_two_looks_against_scipy(self) -> None:
        """The chance of not being rejected twice is a rectangle of a normal in two dimensions, with correlation
        1 / sqrt 2."""
        z, r = stats.norm.ppf(0.975), math.sqrt(0.5)
        plane = stats.multivariate_normal([0, 0], [[1, r], [r, 1]])
        inside = plane.cdf([z, z], lower_limit=[-z, -z])
        self.assertAlmostEqual(testing.exact_peeking(2, 0.05)[1], 1 - inside, places=5)

    def test_the_simulation_finds_the_same(self) -> None:
        """40,000 runs with ten looks, and groups of one and of ten values: the size of the group does not matter."""
        exact = testing.exact_peeking(10, 0.05)
        for group in (1, 10):
            looks = range(group, 10 * group + 1, group)
            found = testing.peeking(looks, 0.05, 40_000, np.random.default_rng(group))
            errors = np.sqrt(exact * (1 - exact) / 40_000)
            self.assertTrue((np.abs(found - exact) < LIMIT * errors).all())
            self.assertTrue((np.diff(found) >= 0).all())


if __name__ == "__main__":
    unittest.main()
