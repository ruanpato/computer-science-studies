"""The Beta distribution, its conjugate update by binomial data, and the posterior predictive distribution."""

from dataclasses import dataclass
from math import comb, exp, lgamma, log, log1p, sqrt

from beta_binomial.special import incomplete_beta, inverse_incomplete_beta, log_beta


@dataclass(frozen=True)
class Beta:
    """A Beta(a, b) distribution on [0, 1], with density x^(a-1) (1-x)^(b-1) / B(a, b)."""

    a: float
    b: float

    def __post_init__(self) -> None:
        if not (self.a > 0 and self.b > 0):
            raise ValueError(
                f"a Beta distribution needs a > 0 and b > 0, not a={self.a} and b={self.b}"
            )

    @property
    def mean(self) -> float:
        return self.a / (self.a + self.b)

    @property
    def variance(self) -> float:
        total = self.a + self.b
        return self.a * self.b / (total * total * (total + 1))

    @property
    def sd(self) -> float:
        return sqrt(self.variance)

    @property
    def mode(self) -> float | None:
        """The most likely value: (a - 1) / (a + b - 2) when a > 1 and b > 1, 0 or 1 when the density only
        falls or only rises, and None for the flat Beta(1, 1) and the U-shaped a < 1, b < 1."""
        a, b = self.a, self.b
        if a > 1 and b > 1:
            return (a - 1) / (a + b - 2)
        if a <= 1 < b or (a < 1 and b == 1):
            return 0.0
        if b <= 1 < a or (b < 1 and a == 1):
            return 1.0
        return None

    def pdf(self, x: float) -> float:
        if not 0.0 <= x <= 1.0:
            return 0.0
        if x in (0.0, 1.0):
            exponent = self.a - 1 if x == 0.0 else self.b - 1
            if exponent > 0:
                return 0.0
            if exponent < 0:
                return float("inf")
            return exp(-log_beta(self.a, self.b))
        log_density = (
            (self.a - 1) * log(x) + (self.b - 1) * log1p(-x) - log_beta(self.a, self.b)
        )
        return exp(log_density)

    def cdf(self, x: float) -> float:
        return incomplete_beta(x, self.a, self.b)

    def ppf(self, q: float) -> float:
        """The quantile: the x with P(θ <= x) = q."""
        return inverse_incomplete_beta(q, self.a, self.b)


def update(prior: Beta, successes: int, trials: int) -> Beta:
    """The posterior Beta(a + x, b + n - x) of a Beta(a, b) prior after x successes in n trials."""
    if not 0 <= successes <= trials:
        raise ValueError(
            f"successes must be from 0 to trials ({trials}), not {successes}"
        )
    return Beta(prior.a + successes, prior.b + trials - successes)


def predictive_pmf(posterior: Beta, future: int, k: int) -> float:
    """P(k successes in the next `future` trials), C(m, k) B(a + k, b + m - k) / B(a, b)."""
    if not 0 <= k <= future:
        return 0.0
    a, b = posterior.a, posterior.b
    return exp(log(comb(future, k)) + log_beta(a + k, b + future - k) - log_beta(a, b))


def predictive(posterior: Beta, future: int) -> list[float]:
    """The posterior predictive distribution of the successes in the next `future` trials: a Beta-Binomial."""
    return [predictive_pmf(posterior, future, k) for k in range(future + 1)]


def predictive_mean(posterior: Beta, future: int) -> float:
    return future * posterior.mean


def predictive_variance(posterior: Beta, future: int) -> float:
    a, b = posterior.a, posterior.b
    return future * a * b * (a + b + future) / ((a + b) ** 2 * (a + b + 1))


def log_marginal_likelihood(prior: Beta, successes: int, trials: int) -> float:
    """ln P(x | n) = ln C(n, x) + ln B(a + x, b + n - x) - ln B(a, b): the evidence for the prior."""
    posterior = update(prior, successes, trials)
    return (
        lgamma(trials + 1)
        - lgamma(successes + 1)
        - lgamma(trials - successes + 1)
        + log_beta(posterior.a, posterior.b)
        - log_beta(prior.a, prior.b)
    )
