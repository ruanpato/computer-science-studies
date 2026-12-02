"""Bootstrap intervals: the sample stands for the population, and is sampled again, with repetition.

How far the mean of a new sample is from the mean of the old one says how far the old one is from the truth, more or less.
No formula and no normal distribution are needed, and it works for any number computed from the data.
"""

import math

import numpy as np

from montecarlo.distributions import Distribution
from montecarlo.intervals import Coverage, check_level, holds, mean_t

Interval = tuple[np.ndarray, np.ndarray]


def resampled(
    data: np.ndarray, copies: int, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """The mean and the standard error of each new sample: one row for each old sample, one column for each copy."""
    samples, size = data.shape
    chosen = (rng.random((samples, copies, size)) * size).astype(int)
    new = data[np.arange(samples)[:, None, None], chosen]
    return new.mean(axis=2), new.std(axis=2, ddof=1) / math.sqrt(size)


def percentile(data: np.ndarray, means: np.ndarray, level: float) -> Interval:
    """The middle `level` of the means of the new samples, as it is."""
    tail = (1 - level) / 2
    lower, upper = np.quantile(means, [tail, 1 - tail], axis=1)
    return lower, upper


def studentised(
    data: np.ndarray, means: np.ndarray, errors: np.ndarray, level: float
) -> Interval:
    """The t interval with its factors taken from the new samples, one for each side.

    (new mean - old mean) / new error plays the part of Student's t. When the data lean to one side, so do its values, and
    the interval leans with them. A copy with all its numbers equal has no error, and says nothing.
    """
    centre = data.mean(axis=1)
    old = data.std(axis=1, ddof=1) / math.sqrt(data.shape[1])
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(errors > 0, (means - centre[:, None]) / errors, np.nan)
    tail = (1 - level) / 2
    low, high = np.nanquantile(t, [tail, 1 - tail], axis=1)
    return centre - high * old, centre - low * old


def bootstrap_coverage(
    one: Distribution,
    size: int,
    level: float,
    repeats: int,
    copies: int,
    rng: np.random.Generator,
) -> list[Coverage]:
    """The t interval and the two bootstrap intervals on the same samples."""
    check_level(level)
    if size < 3 or copies < 100:
        raise ValueError(
            "the bootstrap needs samples of 3 or more and 100 copies or more"
        )
    names = ("t", "percentile", "bootstrap t")
    held = dict.fromkeys(names, 0)
    width = dict.fromkeys(names, 0.0)
    step = max(1, 4_000_000 // (copies * size))
    for start in range(0, repeats, step):
        data = one.sample((min(step, repeats - start), size), rng)
        means, errors = resampled(data, copies, rng)
        found = (
            mean_t(data, 0.0, level),
            percentile(data, means, level),
            studentised(data, means, errors, level),
        )
        for name, interval in zip(names, found, strict=True):
            held[name] += int(holds(interval, one.mean).sum())
            width[name] += float((interval[1] - interval[0]).sum())
    return [
        Coverage(name, held[name] / repeats, width[name] / repeats, repeats)
        for name in names
    ]
