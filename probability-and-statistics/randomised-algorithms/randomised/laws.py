"""Exact laws that need arrays: the comparisons of quicksort, and the false positives of a Bloom filter.

The one of the filter is for ideal hash functions: each of the k positions of each key is uniform over the m bits and
independent of everything else. After k n throws, X bits are on, and another key passes with probability (X / m)^k. X is
random, and its law comes from adding one throw at a time.
"""

import math
from functools import lru_cache
from typing import NamedTuple

import numpy as np

from randomised.bloom import GOLDEN
from randomised.chance import FAILURE, Check, interval
from randomised.quicksort import worst_comparisons


def quicksort_law(n: int) -> np.ndarray:
    """P(c comparisons) for c from 0 to n (n - 1) / 2, with n different items and a random pivot.

    The pivot of n items is the one of rank k + 1 with probability 1 / n, whatever k is. It costs n - 1 comparisons and
    leaves k items on one side and n - 1 - k on the other, which are sorted independently.
    """
    if n > 100:
        raise ValueError("the exact law takes too long above 100 items")
    laws = [np.ones(1)]
    for size in range(1, n + 1):
        law = np.zeros(worst_comparisons(size) + 1)
        for k in range((size + 1) // 2):
            both = np.convolve(laws[k], laws[size - 1 - k])
            mirrored = 1 if 2 * k == size - 1 else 2
            law[size - 1 : size - 1 + len(both)] += mirrored / size * both
        laws.append(law)
    return laws[n]


@lru_cache(maxsize=32)
def occupancy(bits: int, throws: int) -> np.ndarray:
    """P(x bits are on) for x from 0 to bits, after some uniform and independent throws."""
    if bits * throws > 2_000_000_000:
        raise ValueError("the filter is too large for its exact law")
    law = np.zeros(bits + 1)
    law[0] = 1
    stay = np.arange(bits + 1) / bits  # the throw lands on a bit that is on
    low, high = 0, 1  # nothing is left outside law[low:high]
    for _ in range(throws):
        part = law[low:high]
        moved = part * (1 - stay[low:high])
        part *= stay[low:high]
        high = min(high + 1, bits + 1)
        law[low + 1 : high] += moved[: high - low - 1]
        while law[low] < 1e-60:  # this counts for nothing, and takes time
            law[low] = 0
            low += 1
        while law[high - 1] < 1e-60:
            law[high - 1] = 0
            high -= 1
    law.flags.writeable = False  # the cache gives the same array to everybody
    return law


def exact_rate(bits: int, items: int, hashes: int) -> float:
    """E (X / m)^k, the probability that a key that was never added passes."""
    law = occupancy(bits, hashes * items)
    return float(law @ (np.arange(bits + 1) / bits) ** hashes)


@lru_cache(maxsize=32)
def false_positive_law(
    bits: int, items: int, hashes: int, queries: int
) -> tuple[tuple[int, float], ...]:
    """P(c false positives) in one filter, for c from 0 to where nothing is left.

    The queries go to the same filter, so they share its X. Given X they are independent, and the count is binomial. The
    law is the mixture of those binomials.
    """
    law = occupancy(bits, hashes * items)
    x = np.flatnonzero(law > 1e-20)
    x = x[x > 0]
    p = np.minimum((x / bits) ** hashes, 1 - 1e-16)
    top = min(
        queries, math.ceil(queries * p[-1] + 12 * math.sqrt(queries * p[-1]) + 60)
    )
    counts = np.arange(top + 1)
    steps = np.log((queries - counts[:-1]) / (counts[:-1] + 1))
    choose = np.concatenate([[0.0], np.cumsum(steps)])
    total = np.zeros(top + 1)
    for weight, log_p, log_q in zip(law[x], np.log(p), np.log1p(-p), strict=True):
        total += weight * np.exp(choose + counts * log_p + (queries - counts) * log_q)
    return tuple(zip(counts.tolist(), total.tolist(), strict=True))


def rate_check(
    name: str,
    found: int,
    queries: int,
    size: tuple[int, int, int],
    failure: float = FAILURE,
) -> Check:
    """The false positives of one filter beside the exact rate. The size is (bits, items, hashes)."""
    low, high = interval(false_positive_law(*size, queries), failure)
    exact = exact_rate(*size)
    return Check(name, found / queries, exact, low / queries, high / queries)


class Measured(NamedTuple):
    """The average rate of many filters over random hashes, divided by the exact one, and the error of that ratio."""

    ratio: float
    error: float


def excess(
    size: tuple[int, int, int], filters: int, queries: int, rng: np.random.Generator
) -> dict[str, Measured]:
    """How far from ideal the schemes double and separate are, with hashes drawn at random in the place of the keys."""
    bits, items, hashes = size
    steps = np.arange(hashes, dtype=np.uint64)
    exact = exact_rate(*size)

    def double(h: np.ndarray) -> np.ndarray:
        a, b = h & np.uint64(0xFFFFFFFF), h >> np.uint64(32) | np.uint64(1)
        return (a[:, None] + steps * b[:, None]) % np.uint64(bits)

    def separate(h: np.ndarray) -> np.ndarray:
        x = h[:, None] + steps * np.uint64(GOLDEN)
        for factor in (0xFF51AFD7ED558CCD, 0xC4CEB9FE1A85EC53):
            x = (x ^ x >> np.uint64(33)) * np.uint64(factor)
        return (x ^ x >> np.uint64(33)) % np.uint64(bits)

    found = {}
    for name, positions in (("double", double), ("separate", separate)):
        rates = np.empty(filters)
        for one in range(filters):
            on = np.zeros(bits, dtype=bool)
            on[positions(rng.integers(0, 2**64, items, dtype=np.uint64))] = True
            asked = rng.integers(0, 2**64, queries, dtype=np.uint64)
            rates[one] = on[positions(asked)].all(axis=1).mean()
        error = rates.std(ddof=1) / math.sqrt(filters)
        found[name] = Measured(rates.mean() / exact, error / exact)
    return found
