"""Credible intervals of a Beta posterior and confidence intervals of a binomial proportion."""

from dataclasses import dataclass
from math import sqrt
from statistics import NormalDist

from beta_binomial.beta import Beta, update

GOLDEN = (sqrt(5) - 1) / 2


@dataclass(frozen=True)
class Interval:
    name: str
    lower: float
    upper: float

    @property
    def width(self) -> float:
        return self.upper - self.lower

    def contains(self, p: float) -> bool:
        return self.lower <= p <= self.upper


def _check_level(level: float) -> float:
    if not 0.0 < level < 1.0:
        raise ValueError(f"the level must be between 0 and 1, not {level}")
    return 1.0 - level


def z_value(level: float) -> float:
    """The z with P(-z <= Z <= z) = level for a standard normal Z: 1.959964 for 95%."""
    alpha = _check_level(level)
    return NormalDist().inv_cdf(1.0 - alpha / 2.0)


def equal_tailed(posterior: Beta, level: float = 0.95) -> Interval:
    """The interval that leaves (1 - level) / 2 of the posterior on each side."""
    alpha = _check_level(level)
    return Interval(
        "equal-tailed", posterior.ppf(alpha / 2.0), posterior.ppf(1.0 - alpha / 2.0)
    )


def highest_density(posterior: Beta, level: float = 0.95) -> Interval:
    """The shortest interval that holds `level` of the posterior.

    Every interval with that mass is [ppf(t), ppf(t + level)] for some t in [0, 1 - level], and for a
    density with one peak, or none, its width is a function of t with one minimum, which golden-section
    search finds. A U-shaped density (a < 1 and b < 1) has no single shortest interval, and is refused.
    """
    alpha = _check_level(level)
    if posterior.a < 1 and posterior.b < 1:
        raise ValueError(
            "a U-shaped Beta (a < 1 and b < 1) has no single highest-density interval"
        )

    def width(t: float) -> float:
        return posterior.ppf(t + level) - posterior.ppf(t)

    low, high = 0.0, alpha
    left, right = high - GOLDEN * (high - low), low + GOLDEN * (high - low)
    width_left, width_right = width(left), width(right)
    while high - low > 1e-12:
        if width_left <= width_right:
            high, right, width_right = right, left, width_left
            left = high - GOLDEN * (high - low)
            width_left = width(left)
        else:
            low, left, width_left = left, right, width_right
            right = low + GOLDEN * (high - low)
            width_right = width(right)
    candidates = [(width(t), t) for t in (0.0, (low + high) / 2.0, alpha)]
    _, t = min(candidates)
    return Interval("highest-density", posterior.ppf(t), posterior.ppf(t + level))


def credible(prior: Beta, successes: int, trials: int, level: float = 0.95) -> Interval:
    """The equal-tailed credible interval of the posterior of `prior` after the data."""
    return equal_tailed(update(prior, successes, trials), level)


def _check_data(successes: int, trials: int) -> None:
    if trials < 1 or not 0 <= successes <= trials:
        raise ValueError(
            f"need 1 <= trials and 0 <= successes <= trials, not {successes} of {trials}"
        )


def wald(successes: int, trials: int, level: float = 0.95) -> Interval:
    """p̂ ± z sqrt(p̂ (1 - p̂) / n), not clipped to [0, 1]: of width 0 when p̂ is 0 or 1."""
    _check_data(successes, trials)
    estimate = successes / trials
    half = z_value(level) * sqrt(estimate * (1.0 - estimate) / trials)
    return Interval("Wald", estimate - half, estimate + half)


def wilson(successes: int, trials: int, level: float = 0.95) -> Interval:
    """The p where |p̂ - p| <= z sqrt(p (1 - p) / n): the score interval, inside [0, 1]."""
    _check_data(successes, trials)
    z = z_value(level)
    n, x = trials, successes
    centre = (x + z * z / 2.0) / (n + z * z)
    half = z / (n + z * z) * sqrt(x * (n - x) / n + z * z / 4.0)
    return Interval("Wilson", max(0.0, centre - half), min(1.0, centre + half))


def clopper_pearson(successes: int, trials: int, level: float = 0.95) -> Interval:
    """The exact interval from Beta quantiles: Beta(x, n - x + 1) for the lower end, Beta(x + 1, n - x) for the upper."""
    _check_data(successes, trials)
    alpha = _check_level(level)
    n, x = trials, successes
    lower = 0.0 if x == 0 else Beta(x, n - x + 1).ppf(alpha / 2.0)
    upper = 1.0 if x == n else Beta(x + 1, n - x).ppf(1.0 - alpha / 2.0)
    return Interval("Clopper-Pearson", lower, upper)
