"""Quicksort with a pivot chosen at random, and the law of its number of comparisons."""

import math
from collections.abc import Callable, MutableSequence
from fractions import Fraction
from random import Random
from typing import Any

from randomised.chance import FAILURE

type Compare = Callable[[Any, Any], int]
type Pivot = Callable[[int, int], int]  # the index of the pivot of items[low:high]


def three_way(a: Any, b: Any) -> int:
    """Below 0 when a comes first, above 0 when b does, and 0 when they are equal, as the one of C's qsort."""
    return (a > b) - (a < b)


class Counted:
    """A comparison that counts how many times it is called."""

    def __init__(self, compare: Compare = three_way) -> None:
        self.compare = compare
        self.calls = 0

    def __call__(self, a: Any, b: Any) -> int:
        self.calls += 1
        return self.compare(a, b)


def random_pivot(rng: Random) -> Pivot:
    return lambda low, high: low + rng.randrange(high - low)


def first_pivot(low: int, high: int) -> int:
    """The pivot of the simplest quicksort, for the comparison."""
    return low


def quicksort(
    items: MutableSequence[Any], pivot: Pivot, compare: Compare = three_way
) -> int:
    """Sorts in place, and returns the largest number of parts that had to wait.

    Each partition of m items makes m - 1 comparisons and leaves three parts: below, equal to and above the pivot. The
    equal ones are ready. The larger of the other two waits, so at most log2(n) parts wait at a time.
    """
    waiting = [(0, len(items))]
    most = 0
    while waiting:
        low, high = waiting.pop()
        while high - low > 1:
            below, above = partition(items, low, high, pivot(low, high), compare)
            left, right = (low, below), (above, high)
            if below - low > high - above:
                left, right = right, left
            waiting.append(right)
            most = max(most, len(waiting))
            low, high = left
    return most


def partition(
    items: MutableSequence[Any], low: int, high: int, chosen: int, compare: Compare
) -> tuple[int, int]:
    """Puts items[low:high] in the order below, equal, above, and returns where the equal ones start and end."""
    items[low], items[chosen] = items[chosen], items[low]
    pivot = items[low]
    below, above = low, low + 1
    for i in range(low + 1, high):
        order = compare(items[i], pivot)
        if order < 0:
            small = items[i]
            items[i] = items[above]
            items[above] = items[below]
            items[below] = small
            below, above = below + 1, above + 1
        elif order == 0:
            items[i], items[above] = items[above], items[i]
            above += 1
    return below, above


def comparisons(items: list[Any], pivot: Pivot) -> int:
    """The comparisons that it takes to sort a copy of the items."""
    compare = Counted()
    quicksort(items[:], pivot, compare)
    return compare.calls


# ---------------------------------------------------------------- the law of the number of comparisons


def harmonic(n: int, power: int = 1) -> Fraction:
    return sum((Fraction(1, k**power) for k in range(1, n + 1)), Fraction(0))


def expected_comparisons(n: int) -> Fraction:
    """2 (n + 1) H(n) - 4 n, for n different items and a random pivot."""
    return 2 * (n + 1) * harmonic(n) - 4 * n


def comparison_variance(n: int) -> Fraction:
    """7 n^2 - 4 (n + 1)^2 H2(n) - 2 (n + 1) H(n) + 13 n, where H2 adds 1 / k^2."""
    squares = 4 * (n + 1) ** 2 * harmonic(n, 2)
    return 7 * n * n - squares - 2 * (n + 1) * harmonic(n) + 13 * n


def worst_comparisons(n: int) -> int:
    """Every pivot is the smallest or the largest item of its part."""
    return n * (n - 1) // 2


def log_moment(n: int, t: float) -> float:
    """ln E exp(t (C - E C)), where C is the number of comparisons of n items."""
    centres = [0.0]
    moments = [1.0]  # of C - E C, so that nothing overflows
    h = 0.0
    for size in range(1, n + 1):
        h += 1 / size
        centre = 2 * (size + 1) * h - 4 * size
        total = 0.0
        for k in range(size // 2):
            rest = size - 1 - k
            shift = centres[k] + centres[rest] + size - 1 - centre
            total += 2 * moments[k] * moments[rest] * math.exp(t * shift)
        if size % 2:
            k = size // 2
            shift = 2 * centres[k] + size - 1 - centre
            total += moments[k] ** 2 * math.exp(t * shift)
        centres.append(centre)
        moments.append(total / size)
    return math.log(moments[n])


def mean_interval(n: int, runs: int, failure: float = FAILURE) -> tuple[float, float]:
    """Where the mean of some runs stays, except with probability at most failure.

    Chernoff's bound: P(mean - E C >= x) <= exp(-runs (t x - ln E exp(t (C - E C)))) for every t above 0, and the same
    on the other side with t below 0. The t of a normal law with the same variance is close to the best one, and any t
    gives a bound that holds.
    """
    if n < 3:
        raise ValueError("with fewer than 3 items the number of comparisons is fixed")
    price = math.log(2 / failure) / runs
    t = math.sqrt(2 * price / float(comparison_variance(n)))
    centre = float(expected_comparisons(n))
    down, up = ((log_moment(n, s) + price) / s for s in (-t, t))
    return centre + down, centre + up
