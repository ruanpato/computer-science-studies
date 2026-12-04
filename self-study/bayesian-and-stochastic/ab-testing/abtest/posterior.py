"""Which of two Beta posteriors is larger, and by how much.

A and B are independent, A ~ Beta(a, b) and B ~ Beta(c, d). Three ways to P(B > A): draws, quadrature, and a sum that is
exact when c is a whole number.
"""

import math
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from beta_binomial.beta import Beta
from beta_binomial.special import incomplete_beta, log_beta

# The density is cut where it is e^-45, about 3e-20, of its peak.
DROP = 45.0


@dataclass(frozen=True)
class Estimate:
    """A value found by draws, with its standard error."""

    value: float
    error: float


def by_draws(A: Beta, B: Beta, draws: int, rng: np.random.Generator) -> Estimate:
    """The share of the pairs of draws in which B is larger. A share p of n draws has the standard error
    sqrt(p (1 - p) / n)."""
    share = float(np.mean(rng.beta(B.a, B.b, draws) > rng.beta(A.a, A.b, draws)))
    return Estimate(share, math.sqrt(share * (1 - share) / draws))


def loss_by_draws(
    A: Beta, B: Beta, draws: int, rng: np.random.Generator
) -> tuple[Estimate, Estimate]:
    """The mean of max(B - A, 0), what is lost with A, and of max(A - B, 0), what is lost with B."""
    gain = rng.beta(B.a, B.b, draws) - rng.beta(A.a, A.b, draws)
    losses = np.maximum(gain, 0.0), np.maximum(-gain, 0.0)
    return tuple(
        Estimate(float(loss.mean()), float(loss.std(ddof=1) / math.sqrt(draws)))
        for loss in losses
    )


def nodes(one: Beta, finer: int = 1) -> tuple[np.ndarray, np.ndarray]:
    """Points and weights that integrate against the density of a Beta, in the logit u = ln(x / (1 - x)).

    In x the density may be infinite at 0 and at 1. In u it is exp(a u - (a + b) ln(1 + e^u)) / B(a, b): smooth on the whole
    line, with one peak at ln(a / b) and tails that fall like e^(a u) and e^(-b u). For such functions the plain rule of
    equal steps is as good as any: its error falls exponentially with 1 / step. `finer` divides the step, for functions
    that are not smooth.
    """
    peak = math.log(one.a / one.b)
    spread = math.sqrt(1 / one.a + 1 / one.b)

    def log_density(u: np.ndarray | float) -> np.ndarray:
        return one.a * u - (one.a + one.b) * np.logaddexp(0.0, u)

    top = log_density(peak)

    def end(side: int) -> float:
        reach = spread
        while top - log_density(peak + side * reach) < DROP:
            reach *= 1.25
        return peak + side * reach

    low, high = end(-1), end(1)
    count = math.ceil((high - low) / min(0.25, spread / 4) * finer) + 1
    u = np.linspace(low, high, count)
    weights = np.exp(log_density(u) - log_beta(one.a, one.b)) * (u[1] - u[0])
    return u, weights


def logistic(u: float) -> float:
    return 1 / (1 + math.exp(-u)) if u >= 0 else math.exp(u) / (1 + math.exp(u))


def cdf_at_logit(one: Beta, u: float) -> float:
    """P(X <= x) where u is the logit of x. For x above 1/2 it goes through 1 - x, which the logit still knows when x
    itself is rounded to 1."""
    if u <= 0:
        return incomplete_beta(logistic(u), one.a, one.b)
    return 1 - incomplete_beta(logistic(-u), one.b, one.a)


def by_quadrature(A: Beta, B: Beta) -> float:
    """P(B > A), the integral of the density of one posterior times the distribution function of the other.

    The points follow the narrower of the two, so that neither looks like a step."""
    if B.variance <= A.variance:
        u, w = nodes(B)
        return float(w @ [cdf_at_logit(A, x) for x in u])
    u, w = nodes(A)
    return float(w @ [1 - cdf_at_logit(B, x) for x in u])


def log_overlap(A: Beta, B: Beta) -> float:
    """ln h, with h = B(a + c, b + d) / (B(a, b) B(c, d)): the integral of the two densities times x (1 - x)."""
    return log_beta(A.a + B.a, A.b + B.b) - log_beta(A.a, A.b) - log_beta(B.a, B.b)


def by_sum(A: Beta, B: Beta) -> float:
    """P(B > A) for a whole c: the sum over i = 0 ... c - 1 of B(a + i, b + d) / ((d + i) B(1 + i, d) B(a, b)).

    Every term is positive, so nothing cancels. Each one comes from the one before by a product of fractions."""
    c = whole(B.a)
    total, term = 0.0, math.exp(log_beta(A.a, A.b + B.b) - log_beta(A.a, A.b))
    for i in range(c):
        total += term
        term *= (A.a + i) * (B.b + i) / ((A.a + A.b + B.b + i) * (i + 1))
    return total


def as_fraction(A: Beta, B: Beta) -> Fraction:
    """The same sum without any rounding, when the four parameters are whole numbers."""
    a, b, c, d = (whole(x) for x in (A.a, A.b, B.a, B.b))
    # B(a, b + d) / B(a, b) is the product of (b + k) / (a + b + k) for k = 0 ... d - 1.
    term = Fraction(1)
    for k in range(d):
        term *= Fraction(b + k, a + b + k)
    total = Fraction(0)
    for i in range(c):
        total += term
        term *= Fraction((a + i) * (d + i), (a + b + d + i) * (i + 1))
    return total


def whole(x: float) -> int:
    if x != int(x):
        raise ValueError(
            f"the sum needs whole parameters, and {x:g} is not one; use the quadrature"
        )
    return int(x)


def expected_losses(A: Beta, B: Beta) -> tuple[float, float]:
    """(E[max(B - A, 0)], E[max(A - B, 0)]): how much of the rate is lost, on average, by keeping A and by keeping B.

    With p = P(B > A) and the h of `log_overlap`, the first one is (mean B - mean A) p + h (1 / (a + b) + 1 / (c + d)), and
    the second one the same with A and B exchanged. Their difference is the difference of the means.
    """
    better = by_quadrature(A, B)
    worse = by_quadrature(B, A)
    both = math.exp(log_overlap(A, B)) * (1 / (A.a + A.b) + 1 / (B.a + B.b))
    gain = B.mean - A.mean
    return gain * better + both, -gain * worse + both


def losses_by_quadrature(A: Beta, B: Beta) -> tuple[float, float]:
    """The same two numbers as integrals over the narrower of the two. Over A: for a fixed x, E[max(B - x, 0)] =
    E[B] P(B' > x) - x P(B > x), where B' has one more success than B."""
    if B.variance < A.variance:
        loss_b, loss_a = losses_by_quadrature(B, A)
        return loss_a, loss_b
    u, w = nodes(A)
    more = Beta(B.a + 1, B.b)
    above = np.array(
        [
            B.mean * (1 - cdf_at_logit(more, x))
            - logistic(x) * (1 - cdf_at_logit(B, x))
            for x in u
        ]
    )
    below = np.array(
        [logistic(x) * cdf_at_logit(B, x) - B.mean * cdf_at_logit(more, x) for x in u]
    )
    return float(w @ above), float(w @ below)


class Difference:
    """The distribution of B - A, between -1 and 1, as a mean over the narrower of the two.

    A shifted density stops at 0 and at 1, and where one of the parameters is small it stops abruptly. The points are then
    closer to each other."""

    def __init__(self, A: Beta, B: Beta) -> None:
        self.A, self.B = A, B
        self.over_a = A.variance <= B.variance
        narrow, wide = (A, B) if self.over_a else (B, A)
        u, self.weights = nodes(narrow, 16 if min(wide.a, wide.b) < 4 else 1)
        self.x = np.array([logistic(value) for value in u])

    @property
    def mean(self) -> float:
        return self.B.mean - self.A.mean

    @property
    def sd(self) -> float:
        return math.sqrt(self.A.variance + self.B.variance)

    def pdf(self, gap: np.ndarray) -> np.ndarray:
        """The density of the difference: the mean of the density of B at A + gap, or of that of A at B - gap."""
        gap = np.asarray(gap, dtype=float)[:, None]
        wide = self.B if self.over_a else self.A
        points = self.x + gap if self.over_a else self.x - gap
        inside = (points > 0) & (points < 1)
        safe = np.where(inside, points, 0.5)
        logs = (wide.a - 1) * np.log(safe) + (wide.b - 1) * np.log1p(-safe)
        logs -= log_beta(wide.a, wide.b)
        return np.where(inside, np.exp(logs), 0.0) @ self.weights

    def cdf(self, gap: float) -> float:
        """P(B - A <= gap): the mean of P(B <= A + gap), or of P(A >= B - gap)."""
        if self.over_a:
            below = [incomplete_beta(x + gap, self.B.a, self.B.b) for x in self.x]
        else:
            below = [1 - incomplete_beta(x - gap, self.A.a, self.A.b) for x in self.x]
        return float(self.weights @ below)

    def interval(self, level: float = 0.95) -> tuple[float, float]:
        """The equal-tailed credible interval."""
        if not 0 < level < 1:
            raise ValueError(f"the level must be between 0 and 1, not {level:g}")
        return self._quantile((1 - level) / 2), self._quantile((1 + level) / 2)

    def _quantile(self, q: float) -> float:
        """The steps of Newton, with the density as the slope, inside a bracket that shrinks. After a step that leaves the
        bracket, or that does not halve the miss, the next point is the middle of the bracket."""
        low, high, gap, before = -1.0, 1.0, self.mean, math.inf
        while high - low > 1e-9:
            miss = self.cdf(gap) - q
            if abs(miss) < 1e-10:
                break
            low, high = (gap, high) if miss < 0 else (low, gap)
            slope = float(self.pdf(np.array([gap]))[0])
            step = gap - miss / slope if slope > 0 else math.inf
            good = low < step < high and abs(miss) < before / 2
            gap, before = step if good else (low + high) / 2, abs(miss)
        return gap
