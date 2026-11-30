"""The implementation from scratch against SciPy on the same data: the reference library of this work."""

import unittest

import numpy as np
from scipy import optimize, stats

from beta_binomial.beta import Beta, predictive, update
from beta_binomial.intervals import (
    clopper_pearson,
    equal_tailed,
    highest_density,
    wilson,
)
from beta_binomial.special import binomial_pmf, incomplete_beta, inverse_incomplete_beta

PARAMETERS = [(0.5, 0.5), (1, 1), (2, 9), (17, 13), (4.5, 120), (300, 280)]
DATA = [(0, 5), (1, 10), (13, 20), (19, 20), (37, 100), (500, 1000)]


def relative(got: float, want: float) -> float:
    return abs(got - want) / max(abs(want), 1e-300)


class AgainstSciPy(unittest.TestCase):
    def test_the_beta_cdf_and_quantiles_match_scipy(self) -> None:
        for a, b in PARAMETERS:
            for x in np.linspace(0.001, 0.999, 37):
                want = stats.beta.cdf(x, a, b)
                self.assertLessEqual(
                    abs(incomplete_beta(float(x), a, b) - want),
                    1e-13 + 1e-11 * want,
                    msg=f"{a} {b} {x}",
                )
            for q in (1e-4, 0.025, 0.3, 0.5, 0.975, 1 - 1e-4):
                want = stats.beta.ppf(q, a, b)
                self.assertLessEqual(
                    relative(inverse_incomplete_beta(q, a, b), want),
                    1e-10,
                    msg=f"{a} {b} {q}",
                )

    def test_the_binomial_likelihood_matches_scipy(self) -> None:
        for n in (1, 7, 20, 200):
            for p in (0.01, 0.42, 0.97):
                for k in range(n + 1):
                    want = stats.binom.pmf(k, n, p)
                    if want > 1e-300:
                        self.assertLessEqual(
                            relative(binomial_pmf(n, k, p), want), 1e-10
                        )

    def test_the_predictive_matches_the_beta_binomial_of_scipy(self) -> None:
        for a, b in PARAMETERS:
            for future in (1, 5, 30):
                want = stats.betabinom.pmf(np.arange(future + 1), future, a, b)
                for got, expected in zip(
                    predictive(Beta(a, b), future), want, strict=True
                ):
                    self.assertLessEqual(relative(got, float(expected)), 1e-10)

    def test_the_equal_tailed_interval_matches_the_quantiles_of_scipy(self) -> None:
        for x, n in DATA:
            posterior = update(Beta(0.5, 0.5), x, n)
            interval = equal_tailed(posterior, 0.95)
            lower, upper = stats.beta.interval(0.95, posterior.a, posterior.b)
            self.assertLessEqual(relative(interval.lower, lower), 1e-10)
            self.assertLessEqual(relative(interval.upper, upper), 1e-10)

    def test_the_highest_density_interval_matches_a_minimisation_with_scipy(
        self,
    ) -> None:
        for x, n in DATA:
            posterior = update(Beta(1, 1), x, n)
            a, b = posterior.a, posterior.b
            result = optimize.minimize_scalar(
                lambda t, a=a, b=b: (
                    stats.beta.ppf(t + 0.95, a, b) - stats.beta.ppf(t, a, b)
                ),
                bounds=(0.0, 0.05),
                method="bounded",
                options={"xatol": 1e-12},
            )
            want = min(
                float(result.fun),
                stats.beta.ppf(0.95, a, b),
                1 - stats.beta.ppf(0.05, a, b),
            )
            self.assertAlmostEqual(
                highest_density(posterior).width, want, delta=1e-8, msg=f"{x} of {n}"
            )

    def test_wilson_and_clopper_pearson_match_binomtest_of_scipy(self) -> None:
        for x, n in DATA:
            result = stats.binomtest(x, n)
            exact = result.proportion_ci(confidence_level=0.95, method="exact")
            score = result.proportion_ci(confidence_level=0.95, method="wilson")
            ours = clopper_pearson(x, n)
            self.assertAlmostEqual(ours.lower, exact.low, delta=1e-10)
            self.assertAlmostEqual(ours.upper, exact.high, delta=1e-10)
            ours = wilson(x, n)
            self.assertAlmostEqual(ours.lower, score.low, delta=1e-12)
            self.assertAlmostEqual(ours.upper, score.high, delta=1e-12)


if __name__ == "__main__":
    unittest.main()
