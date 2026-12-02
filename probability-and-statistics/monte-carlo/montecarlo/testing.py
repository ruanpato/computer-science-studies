"""The z test and the t test of a mean, the two ways in which they go wrong, and what happens to those who peek.

A test asks whether data like these would be strange if the mean were what somebody claims. The p-value is how often data at
least as far from the claim would come. Rejecting when it is at most alpha is wrong in a share alpha of the cases where the
claim is true: the type I error. The power is how often the test rejects a claim that is false.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from montecarlo.distributions import Distribution, Normal
from montecarlo.intervals import centre_and_half
from montecarlo.limit import batches
from montecarlo.special import (
    normal_cdf,
    normal_pdf,
    normal_quantile,
    t_cdf,
    t_quantile,
    t_two_sided,
)

SIDES = ("two", "less", "greater")


@dataclass(frozen=True)
class Verdict:
    statistic: float  # how many standard errors the mean is from the claim
    p_value: float


def check_sides(sides: str) -> None:
    if sides not in SIDES:
        raise ValueError(f"the alternative is {sides!r}; use {', '.join(SIDES)}")


def z_statistic(data: np.ndarray, claim: float, sigma: float) -> np.ndarray:
    """(mean - claim) / (sigma / sqrt(n)), a standard normal when the claim is true and the data are normal."""
    if not sigma > 0:
        raise ValueError(f"sigma must be above 0, not {sigma:g}")
    return (data.mean(axis=-1) - claim) * math.sqrt(data.shape[-1]) / sigma


def t_statistic(data: np.ndarray, claim: float) -> np.ndarray:
    """(mean - claim) / (s / sqrt(n)), a Student t with n - 1 degrees of freedom when the claim is true and the data are
    normal. A sample with all its numbers equal is infinitely far from any other claim."""
    centre, error = centre_and_half(data)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(centre == claim, 0.0, (centre - claim) / error)


def z_test(data: np.ndarray, claim: float, sigma: float, sides: str = "two") -> Verdict:
    check_sides(sides)
    z = float(z_statistic(np.asarray(data, dtype=float), claim, sigma))
    tails = {"less": z, "greater": -z, "two": -abs(z)}
    return Verdict(z, float(normal_cdf(tails[sides])) * (1 + (sides == "two")))


def t_test(data: np.ndarray, claim: float, sides: str = "two") -> Verdict:
    check_sides(sides)
    values = np.asarray(data, dtype=float)
    t = float(t_statistic(values, claim))
    freedom = len(values) - 1
    if math.isinf(t):
        return Verdict(t, float(sides == ("greater" if t < 0 else "less")))
    if sides == "two":
        return Verdict(t, t_two_sided(t, freedom))
    return Verdict(t, t_cdf(t if sides == "less" else -t, freedom))


def critical(name: str, size: int, alpha: float) -> float:
    """How far the statistic has to be from 0, on either side, for a two-sided test at the level alpha."""
    if not 0 < alpha < 1:
        raise ValueError(f"alpha must be between 0 and 1, not {alpha:g}")
    if name == "t":
        return t_quantile(1 - alpha / 2, size - 1)
    return normal_quantile(1 - alpha / 2)


def z_power(size: int, shift: float, alpha: float) -> float:
    """How often the z test rejects when the true mean is `shift` standard deviations from the claim. The statistic is then
    a normal with mean shift sqrt(n)."""
    limit, move = critical("z", size, alpha), shift * math.sqrt(size)
    return float(normal_cdf(move - limit) + normal_cdf(-move - limit))


def t_power(size: int, shift: float, alpha: float) -> float:
    """The same for the t test, by averaging over the standard deviation that the sample shows.

    The test rejects when |Z + shift sqrt(n)| > limit R, where R = s / sigma. The sample mean and s are independent, and
    (n - 1) R^2 is a chi-square, so the power is an integral over R of the one of a z test with limit R.
    """
    freedom = size - 1
    limit, move = critical("t", size, alpha), shift * math.sqrt(size)
    # The middles of 20,000 equal pieces, far enough to the right for the rest not to matter.
    r = (np.arange(20_000) + 0.5) / 20_000 * (1 + 12 / math.sqrt(freedom))
    logs = (freedom - 1) * np.log(r) - freedom * r**2 / 2
    weights = np.exp(logs - logs.max())
    power = normal_cdf(move - limit * r) + normal_cdf(-move - limit * r)
    return float((weights * power).sum() / weights.sum())


def needed_size(shift: float, power: float, alpha: float) -> int:
    """The smallest sample with which the z test has this power, by doubling and then halving the gap."""
    if not (shift != 0 and alpha < power < 1):
        raise ValueError(
            "a power between alpha and 1 and a shift other than 0 are needed"
        )
    high = 1
    while z_power(high, shift, alpha) < power:
        high *= 2
        if high > 2**40:
            raise ValueError("a shift this small needs a sample that nobody can take")
    low = high // 2
    while high - low > 1:
        middle = (low + high) // 2
        if z_power(middle, shift, alpha) < power:
            low = middle
        else:
            high = middle
    return high


@dataclass(frozen=True)
class Rejections:
    """How often a test rejects, measured and expected."""

    name: str
    size: int
    share: float
    repeats: int
    expected: float = math.nan

    @property
    def error(self) -> float:
        share = self.expected if math.isfinite(self.expected) else self.share
        return math.sqrt(share * (1 - share) / self.repeats)


TESTS = ("z", "z with s", "t")


def rejections(
    one: Distribution,
    shift: float,
    size: int,
    alpha: float,
    repeats: int,
    rng: np.random.Generator,
) -> list[Rejections]:
    """The share of the samples where each test rejects a claim that is `shift` standard deviations below the true mean.

    With shift 0 the claim is true, and the share is the type I error. Otherwise it is the power.
    """
    sigma = math.sqrt(one.variance)
    claim = one.mean - shift * sigma
    count = dict.fromkeys(TESTS, 0)
    limits = {name: critical(name, size, alpha) for name in TESTS}
    for batch in batches(repeats, size):
        data = one.sample((batch, size), rng)
        t = np.abs(t_statistic(data, claim))
        count["z"] += int((np.abs(z_statistic(data, claim, sigma)) > limits["z"]).sum())
        count["z with s"] += int((t > limits["z with s"]).sum())
        count["t"] += int((t > limits["t"]).sum())
    expected = dict.fromkeys(TESTS, math.nan)
    if one.name == "normal":
        expected["z"] = z_power(size, shift, alpha)
        expected["t"] = t_power(size, shift, alpha)
        if shift == 0:
            expected["z with s"] = t_two_sided(limits["z with s"], size - 1)
    return [
        Rejections(name, size, count[name] / repeats, repeats, expected[name])
        for name in TESTS
    ]


def null_p_values(size: int, repeats: int, rng: np.random.Generator) -> np.ndarray:
    """The p-values of the z test when the claim is true: they are uniform between 0 and 1."""
    one = Normal(0.0, 1.0)
    z = np.concatenate(
        [
            z_statistic(one.sample((n, size), rng), 0.0, 1.0)
            for n in batches(repeats, size)
        ]
    )
    return 2 * normal_cdf(-np.abs(z))


def peeking(
    looks: Sequence[int], alpha: float, repeats: int, rng: np.random.Generator
) -> np.ndarray:
    """The share of the runs that have rejected a true claim at some look, up to each one of them.

    The data arrive one by one, and the z test is done again at each of the sizes in `looks`, stopping at the first
    rejection.
    """
    sizes = np.array(sorted(set(looks)))
    if len(sizes) == 0 or sizes[0] < 1:
        raise ValueError("the looks need sizes of 1 or more")
    limit = critical("z", 1, alpha)
    one, stopped = Normal(0.0, 1.0), np.zeros(len(sizes))
    for batch in batches(repeats, int(sizes[-1])):
        sums = one.sample((batch, int(sizes[-1])), rng).cumsum(axis=1)
        z = np.abs(sums[:, sizes - 1]) / np.sqrt(sizes)
        stopped += np.maximum.accumulate(z > limit, axis=1).sum(axis=0)
    return stopped / repeats


def exact_peeking(looks: int, alpha: float, points: int = 1201) -> np.ndarray:
    """The same shares for equally spaced looks, without draws.

    Count the data in groups, so that the sum grows by a standard normal between looks. The density of the sums that have
    not been stopped is kept on a grid: spread it by one normal, cut what is beyond limit sqrt(k), and what is left is the
    share that goes on.
    """
    limit = critical("z", 1, alpha)
    going = np.empty(looks)
    grid = np.linspace(-limit, limit, points)
    density = normal_pdf(grid)
    for k in range(1, looks + 1):
        if k > 1:
            wider = np.linspace(-limit, limit, points) * math.sqrt(k)
            step = grid[1] - grid[0]
            weights = np.full(points, step)
            weights[[0, -1]] /= 2
            density = normal_pdf(wider[:, None] - grid) @ (weights * density)
            grid = wider
        step = grid[1] - grid[0]
        going[k - 1] = step * (density.sum() - (density[0] + density[-1]) / 2)
    return 1 - going
