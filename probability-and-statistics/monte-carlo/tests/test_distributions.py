"""The distributions: the formulas against SciPy, and the draws against the formulas. A simulated number is accepted within
4.5 of its standard errors, and the seeds are fixed."""

import math
import unittest

import numpy as np
from scipy import stats

from markov.compare import LIMIT
from montecarlo import special
from montecarlo.distributions import (
    Binomial,
    Cauchy,
    Exponential,
    Normal,
    Poisson,
    Uniform,
    poisson_by_waiting,
)
from montecarlo.report import gap_limit, largest_gap, moments

PAIRS = [
    (Poisson(0.1), stats.poisson(0.1)),
    (Poisson(3.2), stats.poisson(3.2)),
    (Poisson(250), stats.poisson(250)),
    (Binomial(1, 0.02), stats.binom(1, 0.02)),
    (Binomial(40, 0.3), stats.binom(40, 0.3)),
    (Binomial(1000, 0.002), stats.binom(1000, 0.002)),
    (Normal(120, 8), stats.norm(120, 8)),
    (Normal(-1, 0.01), stats.norm(-1, 0.01)),
    (Exponential(0.5), stats.expon(scale=2)),
    (Exponential(1000), stats.expon(scale=0.001)),
    (Uniform(), stats.uniform()),
]


class Fixed:
    """A generator whose uniform numbers are known."""

    def __init__(self, *values: float) -> None:
        self.values = list(values)

    def random(self, size: int) -> np.ndarray:
        return np.full(size, self.values.pop(0))


class Formulas(unittest.TestCase):
    def test_against_scipy(self) -> None:
        """The mass or density, the distribution function and the first four moments of eleven distributions."""
        for one, reference in PAIRS:
            if one.discrete:
                x = np.arange(-2, int(one.mean + 10 * math.sqrt(one.variance)) + 3)
                theirs = reference.pmf(x)
            else:
                x = np.linspace(
                    one.mean - 5 * math.sqrt(one.variance), one.mean * 5 + 1, 99
                )
                theirs = reference.pdf(x)
            np.testing.assert_allclose(one.pdf(x), theirs, rtol=1e-10, atol=1e-14)
            np.testing.assert_allclose(
                one.cdf(x), reference.cdf(x), rtol=1e-10, atol=1e-13
            )
            found = [one.mean, one.variance, one.third, one.fourth - 3]
            np.testing.assert_allclose(
                found, reference.stats("mvsk"), rtol=1e-9, atol=1e-12
            )

    def test_a_number_between_two_whole_ones(self) -> None:
        """A Poisson is never 2.5, and is at most 2.5 when it is at most 2."""
        one = Poisson(3.2)
        self.assertEqual(one.pdf(np.array([2.5])), 0)
        self.assertEqual(one.cdf(np.array([2.5])), one.cdf(np.array([2])))

    def test_the_normal_and_the_t(self) -> None:
        """The distribution functions and the quantiles far into the tails, where 1 - F has no digits left."""
        z = np.linspace(-37, 8, 200)
        np.testing.assert_allclose(special.normal_cdf(z), stats.norm.cdf(z), rtol=1e-12)
        for q in (1e-300, 1e-12, 0.025, 0.3, 0.5, 0.8, 0.975, 1 - 1e-9):
            self.assertAlmostEqual(
                special.normal_quantile(q), stats.norm.ppf(q), places=10
            )
            for freedom in (1, 2, 9, 200):
                if 1e-200 < q != 0.5:
                    found = special.t_quantile(q, freedom)
                    ratio = found / stats.t.ppf(q, freedom)
                    self.assertAlmostEqual(ratio, 1, places=9)
        self.assertEqual(special.t_quantile(0.5, 3), 0)
        for freedom in (1, 4, 30):
            for t in (-50, -2.1, 0, 0.3, 7):
                theirs = stats.t.cdf(t, freedom)
                self.assertAlmostEqual(special.t_cdf(t, freedom) / theirs, 1, places=10)
            np.testing.assert_allclose(
                special.t_pdf(z, freedom), stats.t.pdf(z, freedom), rtol=1e-10
            )

    def test_parameters_that_make_no_sense(self) -> None:
        cases = [
            (lambda: Poisson(0), "above 0 and at most 1,000,000, not 0"),
            (lambda: Poisson(math.nan), "not nan"),
            (lambda: Binomial(0, 0.5), "1 or more trials"),
            (lambda: Binomial(5, 1.0), "between 0 and 1, not 1"),
            (lambda: Exponential(-1), "the rate must be above 0, not -1"),
            (lambda: Normal(0, 0), "standard deviation must be above 0"),
            (lambda: special.normal_quantile(1.0), "between 0 and 1 is needed"),
        ]
        for make, message in cases:
            with self.assertRaisesRegex(ValueError, message):
                make()


class Draws(unittest.TestCase):
    def test_mean_variance_and_shape(self) -> None:
        """40,000 draws of each distribution: their mean, their variance and the largest gap between distribution
        functions. The limit of the gap is the one that good draws pass 7 times in a million."""
        for seed, (one, _) in enumerate(PAIRS):
            draws = one.sample(40_000, np.random.default_rng(seed))
            for found in moments(one, draws):
                self.assertTrue(found.agrees, (one, found))
            self.assertLess(largest_gap(one, draws), gap_limit(len(draws)), one)

    def test_the_gap_is_the_one_of_kolmogorov_and_smirnov(self) -> None:
        """Against SciPy, on the same draws, with the same p-value at the limit."""
        one = Normal(120, 8)
        draws = one.sample(5000, np.random.default_rng(1))
        found = stats.kstest(draws, stats.norm(120, 8).cdf)
        self.assertAlmostEqual(largest_gap(one, draws), found.statistic, places=14)
        self.assertAlmostEqual(
            stats.kstwo.sf(gap_limit(100_000), 100_000), 6.8e-6, delta=3e-7
        )

    def test_a_wrong_distribution_is_noticed(self) -> None:
        """Draws with a mean of 3.3 do not pass for 3.2, and a t with 10 degrees of freedom does not pass for a normal."""
        rng = np.random.default_rng(2)
        wrong = moments(Poisson(3.2), Poisson(3.3).sample(100_000, rng))
        self.assertFalse(wrong[0].agrees)
        heavy = rng.standard_t(10, 40_000) * math.sqrt(0.8)
        self.assertGreater(largest_gap(Normal(0, 1), heavy), gap_limit(40_000))

    def test_poisson_numbers_made_in_two_ways(self) -> None:
        """The search in a table and the count of exponential waits have the same distribution: a chi-square test on the
        counts of 0 to 8, with a p-value that a right program gives 7 times in a million."""
        rng = np.random.default_rng(3)
        table = Poisson(3.2).sample(50_000, rng)
        waits = poisson_by_waiting(3.2, 50_000, rng)
        counts = [
            np.bincount(np.minimum(one, 8), minlength=9) for one in (table, waits)
        ]
        self.assertGreater(stats.chi2_contingency(counts).pvalue, 6.8e-6)
        self.assertTrue(all(found.agrees for found in moments(Poisson(3.2), waits)))

    def test_the_ends_of_the_uniform(self) -> None:
        """The smallest and the largest number of the generator, 0 and 1 - 2^-53, give finite draws."""
        low, high = 0.0, 1 - 2.0**-53
        self.assertEqual(Exponential(1).sample(1, Fixed(low))[0], 0)
        self.assertAlmostEqual(
            Exponential(1).sample(1, Fixed(high))[0], 53 * math.log(2)
        )
        self.assertEqual(Poisson(3.2).sample(1, Fixed(low))[0], 0)
        self.assertLess(Poisson(3.2).sample(1, Fixed(high))[0], 35)
        self.assertEqual(Binomial(4, 0.5).sample(1, Fixed(high))[0], 4)
        for values in ((low, low), (high, low), (high, high)):
            self.assertTrue(np.isfinite(Normal().sample(2, Fixed(*values))).all())
            self.assertTrue(np.isfinite(Cauchy().sample(1, Fixed(values[0]))).all())

    def test_the_two_normals_of_a_pair(self) -> None:
        """Both coordinates come from the same point, and knowing one says nothing about the other: neither they nor their
        squares are correlated. An odd number of draws works too."""
        both = Normal(0, 1).sample(200_000, np.random.default_rng(4)).reshape(2, -1)
        for x, y in (both, both**2):
            self.assertLess(abs(np.corrcoef(x, y)[0, 1]), LIMIT / math.sqrt(100_000))
        self.assertEqual(Normal().sample(7, np.random.default_rng(1)).shape, (7,))
        self.assertEqual(
            Normal().sample((3, 5), np.random.default_rng(1)).shape, (3, 5)
        )

    def test_the_same_seed_gives_the_same_draws(self) -> None:
        for one, _ in PAIRS:
            first, again, other = (
                one.sample(50, np.random.default_rng(seed)) for seed in (1, 1, 2)
            )
            np.testing.assert_array_equal(first, again)
            if one.variance > 0.5:
                self.assertFalse((first == other).all())


if __name__ == "__main__":
    unittest.main()
