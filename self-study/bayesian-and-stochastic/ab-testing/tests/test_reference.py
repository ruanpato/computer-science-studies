"""The same counts in SciPy, the reference library of this work."""

import unittest

import numpy as np
from scipy import integrate, stats

from abtest import posterior, ztest
from abtest.counts import CASES, Counts
from beta_binomial.beta import Beta

COUNTS = [case.counts for case in CASES.values()] + [
    (Counts(0, 5), Counts(5, 5)),
    (Counts(300, 500), Counts(250, 480)),
    (Counts(12, 4000), Counts(25, 4100)),
]
PRIORS = [Beta(1, 1), Beta(0.5, 0.5), Beta(60, 440)]


class AgainstSciPy(unittest.TestCase):
    def test_probability_and_losses(self) -> None:
        """P(B > A) and both losses equal adaptive quadrature over the distributions of scipy.stats, to nine decimals."""
        for prior in PRIORS:
            for pair in COUNTS:
                A, B = (one.posterior(prior) for one in pair)
                a, b = stats.beta(A.a, A.b), stats.beta(B.a, B.b)
                low = min(a.ppf(1e-13), b.ppf(1e-13))
                high = max(a.ppf(1 - 1e-13), b.ppf(1 - 1e-13))
                points = sorted({a.mean(), b.mean()})

                def area(f, low=low, high=high, points=points) -> float:
                    return integrate.quad(
                        f,
                        low,
                        high,
                        points=points,
                        limit=500,
                        epsabs=1e-12,
                        epsrel=1e-12,
                    )[0]

                better = area(lambda x, a=a, b=b: b.pdf(x) * a.cdf(x))
                self.assertAlmostEqual(posterior.by_quadrature(A, B), better, 9)
                # E[max(B - A, 0)] is the integral of P(A <= x) P(B > x).
                losses = (
                    area(lambda x, a=a, b=b: a.cdf(x) * b.sf(x)),
                    area(lambda x, a=a, b=b: b.cdf(x) * a.sf(x)),
                )
                for ours, theirs in zip(
                    posterior.expected_losses(A, B), losses, strict=True
                ):
                    self.assertAlmostEqual(ours, theirs, 9)

    def test_z_squared_is_the_chi_squared_of_the_table(self) -> None:
        """z^2 and the p-value equal those of chi2_contingency without the correction of Yates."""
        for A, B in COUNTS:
            seen = np.array([[A.yes, A.shown - A.yes], [B.yes, B.shown - B.yes]])
            theirs = stats.chi2_contingency(seen, correction=False)
            ours = ztest.z_test(A, B)
            self.assertAlmostEqual(ours.z**2, theirs.statistic, 9)
            self.assertAlmostEqual(ours.p_value, theirs.pvalue, 9)

    def test_the_interval_of_the_difference(self) -> None:
        """Below the ends found by bisection, quadrature with scipy.stats finds 0.025 and 0.975, also with 10 people."""
        few = [(Counts(0, 10), Counts(0, 8)), (Counts(0, 1), Counts(1, 1))]
        for pair in COUNTS[:5] + few:
            A, B = (one.posterior() for one in pair)
            a, b = stats.beta(A.a, A.b), stats.beta(B.a, B.b)
            ends = posterior.Difference(A, B).interval(0.95)
            for end, share in zip(ends, (0.025, 0.975), strict=True):
                stops = [x for x in (-end, 1 - end, a.mean()) if 0 < x < 1]
                below = integrate.quad(
                    lambda x, a=a, b=b, end=end: a.pdf(x) * b.cdf(x + end),
                    0,
                    1,
                    points=sorted(stops),
                    limit=500,
                )[0]
                self.assertAlmostEqual(below, share, 5, (A, B))
