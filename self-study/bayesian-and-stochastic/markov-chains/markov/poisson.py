"""The Poisson process: arrivals at a constant rate, each one independent of all the others."""

import math

import numpy as np


def check(rate: float, duration: float) -> None:
    if not (rate > 0 and math.isfinite(rate)):
        raise ValueError(f"the rate must be above 0, not {rate:g}")
    if not (duration > 0 and math.isfinite(duration)):
        raise ValueError(f"the duration must be above 0, not {duration:g}")


def arrivals(rate: float, duration: float, rng: np.random.Generator) -> np.ndarray:
    """The instants of the arrivals between 0 and `duration`, gap after gap.

    The gaps are independent and exponential. A uniform U becomes one by inverting the distribution function:
    1 - e^(-rate g) = U gives g = -ln(1 - U) / rate.
    """
    check(rate, duration)
    block = int(rate * duration + 5 * math.sqrt(rate * duration) + 10)
    pieces: list[np.ndarray] = []
    last = 0.0
    while last <= duration:
        times = last - np.cumsum(np.log1p(-rng.random(block))) / rate
        pieces.append(times)
        last = float(times[-1])
    times = np.concatenate(pieces)
    return times[times <= duration]


def scattered(rate: float, duration: float, rng: np.random.Generator) -> np.ndarray:
    """The same process made the other way round: a Poisson number of arrivals, thrown uniformly on the line."""
    check(rate, duration)
    return np.sort(rng.random(rng.poisson(rate * duration)) * duration)


def counts(times: np.ndarray, duration: float, width: float) -> np.ndarray:
    """How many arrivals fell in each window; a last piece shorter than the width is not a window."""
    windows = int(duration / width + 1e-9)
    if width <= 0 or windows < 1:
        raise ValueError(
            f"a window must be wider than 0 and fit in the duration, not {width:g}"
        )
    places = (times / width).astype(int)
    return np.bincount(places[places < windows], minlength=windows)


def poisson_pmf(mean: float, upto: int) -> np.ndarray:
    """P(k arrivals) = e^-m m^k / k!, for k from 0 to `upto`."""
    k = np.arange(upto + 1)
    log_factorials = np.array([math.lgamma(i + 1) for i in k])
    return np.exp(k * math.log(mean) - mean - log_factorials)


def exponential_cdf(rate: float, gaps: np.ndarray) -> np.ndarray:
    return -np.expm1(-rate * gaps)


def ks_distance(cdf_of_sorted: np.ndarray) -> float:
    """The Kolmogorov-Smirnov distance: the largest gap between the steps of the sample and the curve.

    It takes the distribution function at the sorted sample. The steps jump at each value, so the gap is measured
    just before and just after the jump.
    """
    n = len(cdf_of_sorted)
    after = np.arange(1, n + 1) / n - cdf_of_sorted
    before = cdf_of_sorted - np.arange(n) / n
    return float(max(after.max(), before.max()))


def ks_p_value(distance: float, size: int) -> float:
    """The probability of a distance at least this large when the curve is right, for a large sample."""
    x = math.sqrt(size) * distance
    if x < 0.2:
        return 1.0  # 1 - 5e-13 at 0.2, where the alternating series needs many terms
    terms = ((-1) ** (k - 1) * math.exp(-2 * (k * x) ** 2) for k in range(1, 101))
    return min(1.0, 2 * sum(terms))


def grouped(observed: np.ndarray, mean: float) -> tuple[np.ndarray, np.ndarray]:
    """Windows with k arrivals, seen and expected, with both tails grouped until each group expects 5 or more."""
    windows = int(observed.sum())
    expected = windows * poisson_pmf(mean, len(observed) - 1)
    enough = np.flatnonzero(expected >= 5)
    if len(enough) < 2:
        raise ValueError("there are too few windows for a chi-square test")
    first, last = int(enough[0]), int(enough[-1])
    seen = observed[first : last + 1].astype(float)
    hoped = expected[first : last + 1].copy()
    seen[0] += observed[:first].sum()
    hoped[0] += expected[:first].sum()
    seen[-1] += observed[last + 1 :].sum()
    hoped[-1] = windows - hoped[:-1].sum()
    return seen, hoped


def chi_square(seen: np.ndarray, expected: np.ndarray) -> float:
    return float(((seen - expected) ** 2 / expected).sum())


def chi_square_tail(value: float, freedom: int) -> float:
    """P(a chi-square with so many degrees of freedom is at least this value).

    It is Q(s, x) with s = freedom / 2 and x = value / 2. Q(1/2, x) = erfc(sqrt x), Q(1, x) = e^-x, and integrating
    by parts gives Q(s + 1, x) = Q(s, x) + x^s e^-x / Gamma(s + 1).
    """
    if value <= 0:
        return 1.0
    x = value / 2
    s = 0.5 if freedom % 2 else 1.0
    tail = math.erfc(math.sqrt(x)) if freedom % 2 else math.exp(-x)
    while s < freedom / 2 - 0.25:
        tail += math.exp(s * math.log(x) - x - math.lgamma(s + 1))
        s += 1
    return min(1.0, tail)


def waits(times: np.ndarray, instants: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """For somebody who shows up at each instant: the wait for the next arrival, and the whole gap around it.

    The instants must fall between the first and the last arrival.
    """
    following = np.searchsorted(times, instants, side="right")
    return times[following] - instants, times[following] - times[following - 1]
