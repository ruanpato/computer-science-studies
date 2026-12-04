"""The two-proportion z test on the same counts, and how often it rejects when the two rates are equal."""

import math
from dataclasses import dataclass

import numpy as np

from abtest.counts import Counts
from beta_binomial.special import binomial_pmf
from montecarlo.special import normal_cdf, normal_quantile


@dataclass(frozen=True)
class ZTest:
    """z is how many standard errors the two observed rates are apart. p_value: how often equal rates would give counts at
    least as far apart, on either side. p_greater: the same, on the side of B alone."""

    z: float
    p_value: float
    p_greater: float


def z_scores(a: np.ndarray, n_a: int, b: np.ndarray, n_b: int) -> np.ndarray:
    """(rate of B - rate of A) / sqrt(q (1 - q) (1/n_a + 1/n_b)), with q the rate of the two together, which is the best
    guess when they are equal. When nobody or everybody says yes there is no difference to see, and z is 0."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    q = (a + b) / (n_a + n_b)
    variance = q * (1 - q) * (1 / n_a + 1 / n_b)
    gap = b / n_b - a / n_a
    return np.divide(gap, np.sqrt(variance), out=np.zeros_like(gap), where=variance > 0)


def z_test(A: Counts, B: Counts) -> ZTest:
    z = float(z_scores(np.array(A.yes), A.shown, np.array(B.yes), B.shown))
    return ZTest(z, 2 * float(normal_cdf(-abs(z))), float(normal_cdf(-z)))


def critical(alpha: float) -> float:
    """1.96 for 5%: |z| goes beyond it with probability alpha when the rates are equal and the counts are large."""
    if not 0 < alpha < 1:
        raise ValueError(f"alpha must be between 0 and 1, not {alpha:g}")
    return normal_quantile(1 - alpha / 2)


def difference_interval(
    A: Counts, B: Counts, level: float = 0.95
) -> tuple[float, float]:
    """The confidence interval of Wald for the difference of the rates, with a variance for each one. The test asks about
    equal rates and uses one variance for both, so on the border the two may disagree."""
    half = critical(1 - level) * math.sqrt(
        A.rate * (1 - A.rate) / A.shown + B.rate * (1 - B.rate) / B.shown
    )
    gap = B.rate - A.rate
    return gap - half, gap + half


def exact_size(shown: int, rate: float, alpha: float) -> float:
    """How often the test rejects with `shown` people in each variant and one rate for both: the sum, over every pair of
    counts that it rejects, of the probability of the pair."""
    yes = np.arange(shown + 1)
    chance = np.array([binomial_pmf(shown, int(k), rate) for k in yes])
    rejects = np.abs(z_scores(yes[:, None], shown, yes[None, :], shown)) > critical(
        alpha
    )
    return float(chance @ rejects @ chance)


def simulated_size(
    shown: int, rate: float, alpha: float, runs: int, rng: np.random.Generator
) -> float:
    """The same share, from `runs` pairs of equal variants."""
    a, b = rng.binomial(shown, rate, (2, runs))
    return float(np.mean(np.abs(z_scores(a, shown, b, shown)) > critical(alpha)))
