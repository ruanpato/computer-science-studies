"""The central limit theorem and the estimates: what is simulated against what is known."""

import math
import unittest
from itertools import pairwise

import numpy as np
from scipy import integrate, stats

from markov.compare import LIMIT
from montecarlo import estimate, limit
from montecarlo.distributions import Exponential, Poisson


class Limit(unittest.TestCase):
    def test_the_spread_and_the_skewness(self) -> None:
        """For each source with a variance and four sizes: the average of 20,000 means, and their standard deviation, which
        shrinks as 1 / sqrt(n), within 4.5 standard errors."""
        for seed, name in enumerate(("exponential", "uniform", "poisson", "raffle")):
            one, _ = limit.source(name)
            repeats = 20_000
            rows = limit.study(
                one, (1, 5, 30, 200), repeats, np.random.default_rng(seed)
            )
            for row in rows:
                error = row.expected_spread / math.sqrt(repeats)
                self.assertLess(abs(row.centre - one.mean), LIMIT * error)
                self.assertAlmostEqual(
                    row.expected_spread, math.sqrt(one.variance / row.size)
                )
                # The fourth moment of a mean of n draws, and from it the error of a standard deviation.
                fourth = 3 + (one.fourth - 3) / row.size
                error = row.expected_spread * math.sqrt((fourth - 1) / repeats) / 2
                self.assertLess(abs(row.spread - row.expected_spread), LIMIT * error)

    def test_the_distance_to_the_normal(self) -> None:
        """The measured distance is the exact one, up to the noise of 20,000 means, which the limit of Kolmogorov and
        Smirnov bounds."""
        noise = math.sqrt(-math.log(6.8e-6 / 2) / 2 / 20_000)
        for seed, name in enumerate(("exponential", "poisson", "raffle")):
            one, _ = limit.source(name)
            for row in limit.study(
                one, (1, 5, 30, 200), 20_000, np.random.default_rng(seed)
            ):
                self.assertLess(abs(row.distance - row.expected_distance), noise)

    def test_the_exact_distance_of_the_exponential(self) -> None:
        """Against the gamma distribution of SciPy, which is the one of a sum of exponentials."""
        z = np.linspace(-4, 4, 1601)
        for size in (1, 7, 200):
            theirs = stats.gamma(size).cdf(size + z * math.sqrt(size))
            expected = np.abs(theirs - stats.norm.cdf(z)).max()
            found = limit.exact_distance(Exponential(0.5), size)
            self.assertAlmostEqual(found, expected, places=12)

    def test_the_distance_shrinks_as_one_over_the_root(self) -> None:
        """Four times the draws, half the distance. For the exponential it is nearly skewness / (6 sqrt(2 pi n)), which
        comes from the first correction to the normal curve."""
        for name in ("exponential", "poisson", "raffle"):
            one, _ = limit.source(name)
            ratio = limit.exact_distance(one, 400) / limit.exact_distance(one, 1600)
            self.assertAlmostEqual(ratio, 2, delta=0.05)
        first = 2 / (6 * math.sqrt(2 * math.pi * 1000))
        found = limit.exact_distance(Exponential(1), 1000)
        self.assertAlmostEqual(found / first, 1, delta=0.01)

    def test_the_measured_distance_is_the_one_of_scipy(self) -> None:
        """On continuous values it is the statistic of Kolmogorov and Smirnov, and equal values count as one jump."""
        z = np.random.default_rng(5).standard_normal(1000)
        theirs = stats.kstest(z, "norm").statistic
        self.assertAlmostEqual(limit.distance_to_normal(z), theirs, places=14)
        self.assertAlmostEqual(limit.distance_to_normal(np.zeros(10)), 0.5)

    def test_without_a_variance(self) -> None:
        """The mean of n Cauchy draws is again a Cauchy draw: the same quartiles, -1 and 1, for every n. The spread of a
        sample quartile is sqrt(3) / 4 over the density there, which is 1 / (2 pi)."""
        one, _ = limit.source("cauchy")
        error = math.sqrt(3) / 4 * 2 * math.pi / math.sqrt(20_000)
        for size in (1, 10, 200):
            means = limit.sample_means(one, size, 20_000, np.random.default_rng(size))
            low, high = np.quantile(means, [0.25, 0.75])
            self.assertLess(abs(low + 1), LIMIT * error)
            self.assertLess(abs(high - 1), LIMIT * error)

    def test_the_bars_of_a_lattice(self) -> None:
        """The mean of whole numbers is a multiple of 1 / n, and every bar covers as many of them: the densities add up to 1
        and follow the probabilities, without gaps."""
        one = Poisson(0.7)
        for size in (1, 30, 200):
            means = limit.sample_means(one, size, 20_000, np.random.default_rng(6))
            bars = limit.density(one, size, means, means.min(), means.max(), 40)
            self.assertAlmostEqual(float(bars.heights.sum() * bars.width), 1, places=12)
            each = bars.width * size
            self.assertAlmostEqual(each, round(each), places=9)
            total = Poisson(0.7 * size)
            first = np.round(
                bars.left * size + 0.5 + each * np.arange(len(bars.heights))
            )
            theory = total.cdf(first + each - 1) - total.cdf(first - 1)
            error = np.sqrt(theory * (1 - theory) / 20_000) + 1e-4
            self.assertTrue(
                (abs(bars.heights * bars.width - theory) < LIMIT * error).all()
            )

    def test_what_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "use exponential, uniform, poisson"):
            limit.source("dice")
        with self.assertRaisesRegex(ValueError, "1 or more"):
            limit.sample_means(Exponential(), 0, 10, np.random.default_rng(1))


class Estimates(unittest.TestCase):
    def test_the_area_of_the_bitten_pastel(self) -> None:
        """The formula with the two lenses against the integral, by SciPy, of the height that is left at each x."""

        def height(x: float) -> float:
            top = math.sqrt(100 - x * x)
            left = top
            for across, up, radius in estimate.BITES:
                inside = radius**2 - (x - across) ** 2
                if inside > 0:
                    low, high = up - math.sqrt(inside), up + math.sqrt(inside)
                    left -= max(0.0, min(top, high) - max(0.0, low))
            return left

        breaks = [-10, -6, 3, 9]
        ends = [-10, *breaks[1:], 10]
        area = sum(
            integrate.quad(height, a, b, limit=500, epsabs=1e-9)[0]
            for a, b in pairwise(ends)
        )
        self.assertAlmostEqual(estimate.pastel_left(), area, places=6)

    def test_the_spread_of_one_value(self) -> None:
        """The standard deviation that each problem declares is the one of its values, and the average is its answer."""
        for seed, one in enumerate(estimate.PROBLEMS.values()):
            values = one.values(200_000, np.random.default_rng(seed))
            error = one.sigma / math.sqrt(len(values))
            self.assertLess(abs(values.mean() - one.exact), LIMIT * error)
            self.assertAlmostEqual(values.std() / one.sigma, 1, delta=0.02)

    def test_the_error_shrinks_as_one_over_the_root(self) -> None:
        """400 runs with 100, 1,000 and 10,000 points. The average squared error over the variance of theory is 1, give or
        take sqrt(2 / 400), and the slope between the ends is -1/2."""
        for seed, one in enumerate(estimate.PROBLEMS.values()):
            found = estimate.errors(
                one, (100, 1000, 10_000), 400, np.random.default_rng(seed)
            )
            for error in found:
                ratio = (error.measured / error.expected) ** 2
                self.assertLess(abs(ratio - 1), LIMIT * math.sqrt(2 / 400))
            slope = math.log10(found[2].measured / found[0].measured) / 2
            self.assertAlmostEqual(slope, -0.5, delta=0.07)

    def test_four_ways_to_spend_the_points(self) -> None:
        """Each one has the variance of its formula, and each formula is checked by integrals."""
        for points in (2, 10, 100):
            found = estimate.race(points, 20_000, np.random.default_rng(points))
            for name, (measured, expected) in found.items():
                # The errors are normal or lighter than that, so sqrt(2 / runs) is enough.
                ratio = (measured / expected) ** 2
                self.assertLess(abs(ratio - 1), LIMIT * math.sqrt(2 / 20_000), name)
        e = math.e
        pair = integrate.quad(lambda u: ((e**u + e ** (1 - u)) / 2 - e + 1) ** 2, 0, 1)
        self.assertAlmostEqual(estimate.PAIR_VARIANCE, pair[0], places=12)
        pieces = 0.0
        for k in range(10):
            ends = (k / 10, (k + 1) / 10)
            mean = 10 * (e ** ends[1] - e ** ends[0])
            square = 5 * (e ** (2 * ends[1]) - e ** (2 * ends[0]))
            pieces += (square - mean**2) / 100
        self.assertAlmostEqual(estimate.stratified_variance(10) / pieces, 1, places=9)
        # With one evaluation the variance of e^U comes from the series, up to its first missing term.
        self.assertAlmostEqual(
            estimate.stratified_variance(1), estimate.EXP_VARIANCE, places=4
        )

    def test_what_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "use pi, pastel, exp"):
            estimate.problem("cake")
        with self.assertRaisesRegex(ValueError, "an even number, not 5"):
            estimate.race(5, 10, np.random.default_rng(1))


if __name__ == "__main__":
    unittest.main()
