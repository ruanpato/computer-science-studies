"""Confidence intervals: their formulas against SciPy and their coverage against what it has to be."""

import itertools
import math
import unittest

import numpy as np
from scipy import stats

from beta_binomial.intervals import wald as wald_one
from beta_binomial.intervals import wilson as wilson_one
from markov.compare import LIMIT
from montecarlo import bootstrap, intervals
from montecarlo.distributions import Binomial, Exponential, Normal


class Formulas(unittest.TestCase):
    def test_the_mean_against_scipy(self) -> None:
        """The t and the z interval of random samples, at three levels."""
        rng = np.random.default_rng(1)
        for size, level in itertools.product((2, 5, 40), (0.5, 0.95, 0.999)):
            data = rng.normal(3, 2, size)
            error = stats.sem(data)
            theirs = stats.t.interval(level, size - 1, data.mean(), error)
            np.testing.assert_allclose(
                intervals.mean_t(data, 0, level), theirs, rtol=1e-9
            )
            theirs = stats.norm.interval(level, data.mean(), 2 / math.sqrt(size))
            found = intervals.mean_known_sigma(data, 2, level)
            np.testing.assert_allclose(found, theirs, rtol=1e-11)

    def test_the_proportion_against_scipy_and_another_work(self) -> None:
        """Wilson and Clopper-Pearson against binomtest of SciPy, and Wald and Wilson against the formulas, written apart,
        of the Beta-Binomial model: every count out of 1, 20 and 57."""
        for trials, level in itertools.product((1, 20, 57), (0.8, 0.95)):
            x = np.arange(trials + 1)
            found = {
                name: np.array(recipe(x, trials, level))
                for name, recipe in intervals.PROPORTION_RECIPES.items()
            }
            for k in x.tolist():
                test = stats.binomtest(k, trials)
                for name, method in (
                    ("Wilson", "wilson"),
                    ("Clopper-Pearson", "exact"),
                ):
                    theirs = test.proportion_ci(level, method)
                    np.testing.assert_allclose(found[name][:, k], theirs, atol=1e-9)
                for name, one in (("Wald", wald_one), ("Wilson", wilson_one)):
                    other = one(k, trials, level)
                    ends = (other.lower, other.upper)
                    np.testing.assert_allclose(found[name][:, k], ends, atol=1e-12)

    def test_the_ends_of_the_count(self) -> None:
        """With no success the usual interval is the point 0, and the other two reach up to what 20 trials can say."""
        zero = np.array([0])
        self.assertEqual(intervals.wald(zero, 20, 0.95), (0, 0))
        lower, upper = intervals.wilson(zero, 20, 0.95)
        self.assertEqual(lower, 0)
        z = intervals.z_value(0.95)
        self.assertAlmostEqual(float(upper[0]), z * z / (20 + z * z), places=14)
        _, upper = intervals.clopper_pearson(zero, 20, 0.95)
        self.assertAlmostEqual(float(upper[0]), 1 - 0.025 ** (1 / 20), places=12)

    def test_what_is_refused(self) -> None:
        data = np.array([1.0, 2.0])
        cases = [
            (lambda: intervals.mean_t(data, 0, 1.0), "between 0 and 1, not 1"),
            (lambda: intervals.mean_t(data[:1], 0, 0.95), "a sample of 2 or more"),
            (lambda: intervals.mean_known_sigma(data, 0, 0.95), "above 0, not 0"),
        ]
        for call, message in cases:
            with self.assertRaisesRegex(ValueError, message):
                call()


class Coverage(unittest.TestCase):
    def test_the_mean_of_normal_data(self) -> None:
        """40,000 samples of 2, 5 and 30. The z with a known sigma and the t cover what they promise. The z with the s of the
        sample covers as often as |T| <= z, which with two values is 70%."""
        for size, level in ((2, 0.95), (5, 0.95), (5, 0.8), (30, 0.95)):
            rng = np.random.default_rng(size)
            for one in intervals.mean_coverage(Normal(), size, level, 40_000, rng):
                gap = abs(one.covered - one.exact)
                self.assertLess(gap, LIMIT * one.error, (size, one))
        share = intervals.exact_mean_coverage("z with s", 2, 0.95)
        self.assertAlmostEqual(share, 1 - 2 * stats.t.sf(stats.norm.ppf(0.975), 1))
        self.assertAlmostEqual(share, 0.70, delta=0.005)

    def test_the_mean_of_lopsided_data(self) -> None:
        """With exponential data the t is below its promise, by less as the sample grows. There the truth is known in another
        way: 2 n mean / mu is a chi-square, and the interval that it gives keeps the promise."""
        rng = np.random.default_rng(7)
        one, seen = Exponential(0.5), []
        for size in (5, 30, 200):
            found = intervals.mean_coverage(one, size, 0.95, 20_000, rng)[2]
            seen.append(found.covered)
            data = one.sample((20_000, size), rng)
            low, high = stats.chi2.ppf([0.025, 0.975], 2 * size)
            total = 2 * data.sum(axis=1)
            share = intervals.holds((total / high, total / low), one.mean).mean()
            self.assertLess(abs(share - 0.95), LIMIT * math.sqrt(0.95 * 0.05 / 20_000))
        self.assertLess(seen[0], 0.90)
        self.assertEqual(seen, sorted(seen))
        self.assertGreater(seen[2], 0.94)

    def test_the_proportion(self) -> None:
        """Nine pairs of n and p, the rare ones included. The simulated coverage is the exact one, the usual interval falls to a
        third where it fails, and Clopper-Pearson is never below 95%."""
        for seed, (trials, p) in enumerate(
            itertools.product((20, 100, 1000), (0.002, 0.02, 0.5))
        ):
            rng = np.random.default_rng(seed)
            found = intervals.proportion_coverage(trials, p, 0.95, 40_000, rng)
            for one in found:
                gap = abs(one.covered - one.exact)
                self.assertLessEqual(gap, LIMIT * one.error + 1e-12, (trials, p, one))
            self.assertGreaterEqual(found[2].exact, 0.95 - 1e-12)
            if (trials, p) == (20, 0.02):
                # Only 1 to 4 breakages give an interval that holds 0.02, and none is the usual outcome.
                self.assertAlmostEqual(found[0].exact, 0.3318, places=4)
                self.assertLess(found[0].exact, 1 - 0.98**20)

    def test_the_exact_coverage_is_a_sum(self) -> None:
        """Against a sum over the counts with the probabilities of SciPy."""
        x = np.arange(101)
        lower, upper = intervals.wilson(x, 100, 0.95)
        inside = (lower <= 0.02) & (0.02 <= upper)
        expected = stats.binom.pmf(x, 100, 0.02)[inside].sum()
        rng = np.random.default_rng(1)
        found = intervals.proportion_coverage(100, 0.02, 0.95, 100, rng)[1]
        self.assertAlmostEqual(found.exact, expected, places=12)
        self.assertEqual(Binomial(100, 0.02).mean, 2)


class Bootstrap(unittest.TestCase):
    def test_the_copies_are_samples_of_the_sample(self) -> None:
        """Of three values there are 27 equally likely copies. Their means appear as often as they should."""
        data = np.array([[1.0, 2.0, 4.0]])
        means, errors = bootstrap.resampled(data, 100_000, np.random.default_rng(2))
        every = [np.mean(copy) for copy in itertools.product(data[0], repeat=3)]
        values, counts = np.unique(np.round(every, 9), return_counts=True)
        found, seen = np.unique(np.round(means, 9), return_counts=True)
        np.testing.assert_allclose(found, values)
        expected = counts / 27
        spread = np.sqrt(expected * (1 - expected) / 100_000)
        self.assertTrue((np.abs(seen / 100_000 - expected) < LIMIT * spread).all())
        # Three of the 27 repeat one value three times, and have no error.
        equal = (errors == 0).mean()
        self.assertLess(abs(equal - 1 / 9), LIMIT * math.sqrt(8 / 81 / 100_000))

    def test_against_scipy(self) -> None:
        """The percentile interval of 40 values, beside the one of scipy.stats.bootstrap with its own draws. A quantile at
        0.025 of 20,000 copies has a standard error of about 0.02 standard errors of the mean, and both have it."""
        rng = np.random.default_rng(3)
        data = Exponential(0.5).sample((1, 40), rng)
        means, _ = bootstrap.resampled(data, 20_000, rng)
        found = np.array(bootstrap.percentile(data, means, 0.95)).ravel()
        theirs = stats.bootstrap(
            (data[0],), np.mean, n_resamples=20_000, method="percentile", rng=rng
        ).confidence_interval
        one = stats.sem(data[0])
        density = stats.norm.pdf(stats.norm.ppf(0.025))
        error = one * math.sqrt(0.025 * 0.975 / 20_000) / density * math.sqrt(2)
        self.assertLess(np.abs(found - theirs).max(), LIMIT * error)

    def test_the_coverage_on_lopsided_data(self) -> None:
        """Ten exponential values, 3,000 samples: the percentiles cover least, the t is in the middle, and the bootstrap t
        comes closest to 95%, with the widest intervals."""
        rng = np.random.default_rng(4)
        found = bootstrap.bootstrap_coverage(Exponential(), 10, 0.95, 3000, 499, rng)
        plain, middle, leaning = found
        self.assertLess(middle.covered, plain.covered)
        self.assertLess(plain.covered, leaning.covered)
        self.assertLess(abs(leaning.covered - 0.95), 0.03)
        self.assertLess(middle.width, plain.width)
        self.assertLess(plain.width, leaning.width)

    def test_on_normal_data_the_t_keeps_its_promise(self) -> None:
        rng = np.random.default_rng(5)
        found = bootstrap.bootstrap_coverage(Normal(), 10, 0.95, 3000, 499, rng)[0]
        self.assertLess(
            abs(found.covered - 0.95), LIMIT * math.sqrt(0.95 * 0.05 / 3000)
        )

    def test_what_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "samples of 3 or more"):
            bootstrap.bootstrap_coverage(
                Normal(), 2, 0.95, 10, 999, np.random.default_rng(1)
            )


if __name__ == "__main__":
    unittest.main()
