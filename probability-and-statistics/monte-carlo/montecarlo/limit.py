"""The central limit theorem: the mean of many independent draws is nearly normal, whatever they are drawn from.

Nearly is measured here. The distance between two distributions is the largest gap between their distribution functions.
"""

import math
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

import numpy as np

from montecarlo.distributions import (
    Binomial,
    Cauchy,
    Distribution,
    Exponential,
    Poisson,
    Uniform,
)
from montecarlo.special import normal_cdf

BATCH = 2_000_000  # numbers drawn at a time

SOURCES: dict[str, tuple[Distribution, str]] = {
    "exponential": (Exponential(0.5), "minutes until Sir Pounce breaks another mug"),
    "uniform": (Uniform(), "where on the shelf he stops, from end to end"),
    "poisson": (Poisson(0.7), "mugs broken in a quiet morning"),
    "raffle": (Binomial(1, 0.02), "one ticket of a raffle with 2 prizes in 100"),
    "cauchy": (Cauchy(), "where a spinning torch lights a wall, which has no mean"),
}


def source(name: str) -> tuple[Distribution, str]:
    if name not in SOURCES:
        raise ValueError(f"there is no source {name!r}; use {', '.join(SOURCES)}")
    return SOURCES[name]


def batches(repeats: int, size: int) -> Iterator[int]:
    """How many of the repeats to do at a time, so that no array has more than BATCH numbers."""
    step = max(1, BATCH // size)
    for start in range(0, repeats, step):
        yield min(step, repeats - start)


def sample_means(
    one: Distribution, size: int, repeats: int, rng: np.random.Generator
) -> np.ndarray:
    """The mean of `size` draws, `repeats` times."""
    if size < 1 or repeats < 2:
        raise ValueError("the size must be 1 or more, and the repeats 2 or more")
    return np.concatenate(
        [
            one.sample((count, size), rng).mean(axis=1)
            for count in batches(repeats, size)
        ]
    )


def standardised(means: np.ndarray, one: Distribution, size: int) -> np.ndarray:
    """(mean - mu) sqrt(n) / sigma, which the theorem says is nearly a standard normal."""
    return (means - one.mean) * math.sqrt(size / one.variance)


def distance_to_normal(z: np.ndarray) -> float:
    """The largest gap between the share of the values up to each point and the normal distribution function.

    The share jumps at each value, so the gap is looked at just before and just after each one. Equal values jump
    together: only the first and the last of them count.
    """
    values, counts = np.unique(z, return_counts=True)
    after = np.cumsum(counts) / len(z)
    before = after - counts / len(z)
    theory = normal_cdf(values)
    return float(np.maximum(np.abs(after - theory), np.abs(before - theory)).max())


def exact_distance(one: Distribution, size: int) -> float:
    """The same gap without draws, for the sources whose sum has a known distribution; not a number for the others.

    The sum of n exponentials with rate 1 is at most x when a Poisson number with mean x is at least n: both say that
    the n-th event came before x. The sum of n Poisson numbers is Poisson, and the sum of n coins is binomial.
    """
    if isinstance(one, Exponential):
        z = np.linspace(-4, 4, 1601)
        sums = size + z * math.sqrt(size)
        k = np.arange(size)
        logs = np.cumsum(np.log(np.maximum(k, 1)))
        found = np.zeros(len(z))
        inside = sums > 0
        terms = k * np.log(sums[inside])[:, None] - sums[inside][:, None] - logs
        found[inside] = 1 - np.exp(terms).sum(axis=1)
        return float(np.abs(found - normal_cdf(z)).max())
    if isinstance(one, Poisson):
        total: Poisson | Binomial = Poisson(one.mean * size)
    elif isinstance(one, Binomial):
        total = Binomial(one.trials * size, one.p)
    else:
        return math.nan
    k = np.arange(len(total.ends))
    theory = normal_cdf((k - total.mean) / math.sqrt(total.variance))
    before = np.concatenate([[0.0], total.ends[:-1]])
    return float(np.maximum(np.abs(total.ends - theory), np.abs(before - theory)).max())


@dataclass(frozen=True)
class Row:
    """What the means of `size` draws look like."""

    size: int
    centre: float  # their average
    spread: float  # their standard deviation
    expected_spread: float  # sigma / sqrt(n)
    lopsided: float  # their skewness
    expected_lopsided: float  # the skewness of one draw over sqrt(n)
    distance: float  # from the normal, measured
    expected_distance: float  # from the normal, exact
    means: np.ndarray


def study(
    one: Distribution, sizes: Sequence[int], repeats: int, rng: np.random.Generator
) -> list[Row]:
    rows = []
    for size in sizes:
        means = sample_means(one, size, repeats, rng)
        centre, spread = float(means.mean()), float(means.std(ddof=1))
        known = math.isfinite(one.variance)
        rows.append(
            Row(
                size,
                centre,
                spread,
                math.sqrt(one.variance / size),
                float((((means - centre) / spread) ** 3).mean()),
                one.third / math.sqrt(size),
                distance_to_normal(standardised(means, one, size))
                if known
                else math.nan,
                exact_distance(one, size) if known else math.nan,
                means,
            )
        )
    return rows


def quartile_width(values: np.ndarray) -> float:
    """The width of the middle half, which exists even when the variance does not."""
    low, high = np.quantile(values, [0.25, 0.75])
    return float(high - low)


@dataclass(frozen=True)
class Bars:
    """A histogram as densities: bar k goes from left + k width to left + (k + 1) width."""

    left: float
    width: float
    heights: np.ndarray

    def in_errors(self, centre: float, error: float) -> "Bars":
        """The same bars, measured in standard errors from a centre."""
        left = (self.left - centre) / error
        return Bars(left, self.width / error, self.heights * error)


def density(
    one: Distribution,
    size: int,
    means: np.ndarray,
    low: float,
    high: float,
    pieces: int,
) -> Bars:
    """The histogram of the means between two ends, in about so many pieces.

    The mean of n whole numbers is a multiple of 1 / n. Each bar then covers the same number of those multiples, with the
    edges halfway between two of them. Otherwise some bars would catch one more than their neighbours, and stand out.
    """
    width = (high - low) / pieces
    if one.discrete:
        together = max(1, math.ceil(width * size - 1e-9))
        first = math.floor(low * size)
        left, width = (first - 0.5) / size, together / size
        pieces = math.ceil((high - left) / width)
    else:
        left = low
    edges = left + width * np.arange(pieces + 1)
    counts, _ = np.histogram(means, edges)
    return Bars(left, width, counts / len(means) / width)
