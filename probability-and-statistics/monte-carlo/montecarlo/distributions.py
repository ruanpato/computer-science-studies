"""Distributions with their formulas, and draws that start from uniform numbers.

Every draw begins with U, uniform between 0 and 1. A distribution function F turns it into anything: the smallest x with
F(x) > U has the distribution F, because P(F(x) > U) = F(x). When F has an inverse that is easy to write, that is a formula.
When X is a whole number, it is a search in a table. The normal has no such formula, and uses two uniforms and a turn of
the plane.
"""

import math
from dataclasses import dataclass
from functools import cached_property
from typing import Protocol

import numpy as np

from montecarlo.special import normal_cdf, normal_pdf

LARGEST_MEAN = 1e6


class Distribution(Protocol):
    """What the other modules ask of a distribution. `third` is the skewness E[(X - mean)^3] / sd^3, and `fourth` is
    E[(X - mean)^4] / sd^4, which is 3 for a normal."""

    name: str
    discrete: bool
    mean: float
    variance: float
    third: float
    fourth: float

    def pdf(self, x: np.ndarray) -> np.ndarray: ...

    def cdf(self, x: np.ndarray) -> np.ndarray: ...

    def sample(
        self, size: int | tuple[int, ...], rng: np.random.Generator
    ) -> np.ndarray: ...


def check(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def log_factorials(largest: int) -> np.ndarray:
    """ln k! for k = 0, 1, ..., largest, as a running sum of logarithms."""
    return np.concatenate([[0.0], np.cumsum(np.log(np.arange(1, largest + 1)))])


class Table:
    """A distribution on 0, 1, 2, ..., by its probabilities. Subclasses give `probabilities`."""

    discrete = True
    probabilities: np.ndarray

    @cached_property
    def ends(self) -> np.ndarray:
        """P(X <= k) for each k of the table. Rounding may leave the last sum a hair away from 1, and the division puts it
        there."""
        sums = np.cumsum(self.probabilities)
        return sums / sums[-1]

    def pdf(self, x: np.ndarray) -> np.ndarray:
        x = np.asarray(x)
        k = np.clip(x, 0, len(self.probabilities) - 1).astype(int)
        return np.where(k == x, self.probabilities[k], 0.0)

    def cdf(self, x: np.ndarray) -> np.ndarray:
        k = np.floor(np.asarray(x)).astype(int)
        inside = np.clip(k, 0, len(self.ends) - 1)
        return np.where(k < 0, 0.0, self.ends[inside])

    def sample(
        self, size: int | tuple[int, ...], rng: np.random.Generator
    ) -> np.ndarray:
        """The first k with P(X <= k) > U, by binary search. U is below 1, so there is always one."""
        return np.searchsorted(self.ends, rng.random(size), side="right")


class Poisson(Table):
    """How many times something happens in a while, when it happens at a constant rate and forgets its past."""

    name = "poisson"

    def __init__(self, mean: float = 3.2) -> None:
        check(
            0 < mean <= LARGEST_MEAN,
            f"the mean of a Poisson must be above 0 and at most {LARGEST_MEAN:,.0f}, not {mean:g}",
        )
        self.mean = self.variance = mean
        self.third = 1 / math.sqrt(mean)
        self.fourth = 3 + 1 / mean
        # Far beyond the mean the probabilities are too small for any uniform number to reach them.
        largest = int(mean + 12 * math.sqrt(mean) + 40)
        k = np.arange(largest + 1)
        self.probabilities = np.exp(k * math.log(mean) - mean - log_factorials(largest))


class Binomial(Table):
    """How many of `trials` independent trials succeed. With one trial it is a coin, fair or not."""

    name = "binomial"

    def __init__(self, trials: int, p: float) -> None:
        check(trials >= 1, f"a binomial needs 1 or more trials, not {trials}")
        check(0 < p < 1, f"the probability must be between 0 and 1, not {p:g}")
        self.trials, self.p = trials, p
        self.mean, self.variance = trials * p, trials * p * (1 - p)
        self.third = (1 - 2 * p) / math.sqrt(self.variance)
        self.fourth = 3 + (1 - 6 * p * (1 - p)) / self.variance
        k = np.arange(trials + 1)
        logs = log_factorials(trials)
        ways = logs[-1] - logs - logs[::-1]
        self.probabilities = np.exp(
            ways + k * math.log(p) + (trials - k) * math.log1p(-p)
        )


@dataclass(frozen=True)
class Exponential:
    """How long to wait for the next time, when nobody remembers the last one."""

    rate: float = 0.5
    name = "exponential"
    discrete = False
    third = 2.0
    fourth = 9.0

    def __post_init__(self) -> None:
        good = self.rate > 0 and math.isfinite(self.rate)
        check(good, f"the rate must be above 0, not {self.rate:g}")

    @property
    def mean(self) -> float:
        return 1 / self.rate

    @property
    def variance(self) -> float:
        return 1 / self.rate**2

    def pdf(self, x: np.ndarray) -> np.ndarray:
        x = np.asarray(x, dtype=float)
        return np.where(x < 0, 0.0, self.rate * np.exp(-self.rate * np.maximum(x, 0)))

    def cdf(self, x: np.ndarray) -> np.ndarray:
        return -np.expm1(-self.rate * np.maximum(np.asarray(x, dtype=float), 0))

    def sample(
        self, size: int | tuple[int, ...], rng: np.random.Generator
    ) -> np.ndarray:
        """1 - e^(-rate x) = U gives x = -ln(1 - U) / rate. log1p keeps the digits of a small U, and 1 - U is never 0."""
        return -np.log1p(-rng.random(size)) / self.rate


@dataclass(frozen=True)
class Normal:
    """The bell curve."""

    mean: float = 120.0
    sd: float = 8.0
    name = "normal"
    discrete = False
    third = 0.0
    fourth = 3.0

    def __post_init__(self) -> None:
        good = self.sd > 0 and math.isfinite(self.sd) and math.isfinite(self.mean)
        check(good, f"the standard deviation must be above 0, not {self.sd:g}")

    @property
    def variance(self) -> float:
        return self.sd**2

    def pdf(self, x: np.ndarray) -> np.ndarray:
        return normal_pdf((np.asarray(x) - self.mean) / self.sd) / self.sd

    def cdf(self, x: np.ndarray) -> np.ndarray:
        return normal_cdf((np.asarray(x) - self.mean) / self.sd)

    def sample(
        self, size: int | tuple[int, ...], rng: np.random.Generator
    ) -> np.ndarray:
        """Box and Muller: two independent normals are the coordinates of a point with a uniform angle and a squared
        radius that is exponential with mean 2."""
        count = math.prod(size) if isinstance(size, tuple) else size
        half = (count + 1) // 2
        radius = np.sqrt(-2 * np.log1p(-rng.random(half)))
        angle = 2 * math.pi * rng.random(half)
        both = np.concatenate([radius * np.cos(angle), radius * np.sin(angle)])
        return self.mean + self.sd * both[:count].reshape(size)


@dataclass(frozen=True)
class Uniform:
    """What every draw starts from."""

    name = "uniform"
    discrete = False
    mean = 0.5
    variance = 1 / 12
    third = 0.0
    fourth = 1.8

    def pdf(self, x: np.ndarray) -> np.ndarray:
        x = np.asarray(x)
        return ((x >= 0) & (x <= 1)).astype(float)

    def cdf(self, x: np.ndarray) -> np.ndarray:
        return np.clip(np.asarray(x, dtype=float), 0, 1)

    def sample(
        self, size: int | tuple[int, ...], rng: np.random.Generator
    ) -> np.ndarray:
        return rng.random(size)


@dataclass(frozen=True)
class Cauchy:
    """Where a torch that spins at a steady pace lights a straight wall. It has no mean and no variance."""

    name = "cauchy"
    discrete = False
    mean = math.nan
    variance = math.nan
    third = math.nan
    fourth = math.nan

    def pdf(self, x: np.ndarray) -> np.ndarray:
        return 1 / (math.pi * (1 + np.asarray(x) ** 2))

    def cdf(self, x: np.ndarray) -> np.ndarray:
        return 0.5 + np.arctan(np.asarray(x)) / math.pi

    def sample(
        self, size: int | tuple[int, ...], rng: np.random.Generator
    ) -> np.ndarray:
        return np.tan(math.pi * (rng.random(size) - 0.5))


def poisson_by_waiting(mean: float, size: int, rng: np.random.Generator) -> np.ndarray:
    """A Poisson number, counted: exponential waits with rate 1, one after the other, while they fit in `mean`.

    It is slow, one wait for each event, and needs no formula of the Poisson at all.
    """
    waits = Exponential(1.0)
    counts = np.zeros(size, dtype=int)
    clock = waits.sample(size, rng)
    while (inside := clock <= mean).any():
        counts += inside
        clock = np.where(inside, clock + waits.sample(size, rng), np.inf)
    return counts
