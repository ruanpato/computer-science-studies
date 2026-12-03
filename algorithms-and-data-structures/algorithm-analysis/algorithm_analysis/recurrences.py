"""The comparisons of merge sort, quick sort and binary search, twice: by their recurrences, and by the formulas that
solve them. The tests compare the two."""

import math
from functools import cache


def lg_floor(n: int) -> int:
    return n.bit_length() - 1


def lg_ceiling(n: int) -> int:
    return (n - 1).bit_length()


@cache
def harmonic(n: int, power: int = 1) -> float:
    """1 + 1/2^power + ... + 1/n^power."""
    return math.fsum(1 / i**power for i in range(1, n + 1))


# Merge sort: both halves, and a merge.


@cache
def merge_worst(n: int) -> int:
    """Every merge of n items compares n - 1 times: the last item of each half is the last one of the other."""
    return 0 if n < 2 else merge_worst(n // 2) + merge_worst(n - n // 2) + n - 1


def merge_worst_solved(n: int) -> int:
    return n * lg_ceiling(n) - 2 ** lg_ceiling(n) + 1


@cache
def merge_best(n: int) -> int:
    """Every merge compares once for each item of the smaller half, as on sorted items."""
    return 0 if n < 2 else merge_best(n // 2) + merge_best(n - n // 2) + n // 2


def merge_best_solved(n: int) -> float:
    """For a power of two."""
    return n / 2 * math.log2(n)


@cache
def merge_average(n: int) -> float:
    """Items in random order. Merging p with q leaves, on average, p/(q + 1) + q/(p + 1) items without a comparison."""
    if n < 2:
        return 0.0
    p, q = n // 2, n - n // 2
    return merge_average(p) + merge_average(q) + n - p / (q + 1) - q / (p + 1)


# Binary search: one half, and a comparison.


@cache
def search_worst(n: int) -> int:
    """The comparisons to find a place among n sorted items, always in the larger side."""
    return 0 if n == 0 else 1 + search_worst(n // 2)


def search_worst_solved(n: int) -> int:
    return lg_floor(n) + 1


@cache
def search_best(n: int) -> int:
    """The same, always in the smaller side, which is the right one."""
    return 0 if n == 0 else 1 + search_best(n - n // 2 - 1)


def search_best_solved(n: int) -> int:
    return lg_floor(n + 1)


@cache
def search_paths(n: int) -> int:
    """The comparisons of the n + 1 different searches among n items, added."""
    if n == 0:
        return 0
    return n + 1 + search_paths(n // 2) + search_paths(n - n // 2 - 1)


def search_average(n: int) -> float:
    return search_paths(n) / (n + 1)


# Quick sort: n - 1 comparisons with the pivot, and the two sides.


def quick_worst(n: int) -> int:
    """One side is empty in every call."""
    return sum(range(n))


def quick_worst_solved(n: int) -> int:
    return n * (n - 1) // 2


def quick_averages(largest: int) -> list[float]:
    """For 0 to `largest` items in random order: the pivot is the smallest, the second, ... with the same chance."""
    averages, total = [0.0], 0.0
    for n in range(1, largest + 1):
        averages.append(n - 1 + 2 * total / n)
        total += averages[-1]
    return averages


def quick_average_solved(n: int) -> float:
    return 2 * (n + 1) * harmonic(n) - 4 * n


def quick_deviations(largest: int) -> list[float]:
    """The standard deviation for 0 to `largest` items in random order, from the averages of the squares."""
    averages = quick_averages(largest)
    squares = [0.0]
    for n in range(1, largest + 1):
        both = range(n)
        sides = 2 * math.fsum(averages[i] for i in both) / n
        products = 2 * math.fsum(averages[i] * averages[n - 1 - i] for i in both) / n
        square = 2 * math.fsum(squares[i] for i in both) / n
        squares.append((n - 1) ** 2 + 2 * (n - 1) * sides + products + square)
    return [
        math.sqrt(max(square - average**2, 0.0))
        for square, average in zip(squares, averages, strict=True)
    ]


def quick_deviation_solved(n: int) -> float:
    variance = (
        7 * n**2
        - 4 * (n + 1) ** 2 * harmonic(n, 2)
        - 2 * (n + 1) * harmonic(n)
        + 13 * n
    )
    return math.sqrt(max(variance, 0.0))


# Binary insertion sort: a binary search among 1, 2, ..., n - 1 items.


@cache
def binary_insertion_worst(n: int) -> int:
    return sum(search_worst(i) for i in range(1, n))


@cache
def binary_insertion_best(n: int) -> int:
    return sum(search_best(i) for i in range(1, n))


@cache
def binary_insertion_average(n: int) -> float:
    return math.fsum(search_average(i) for i in range(1, n))


# A quick sort whose pivot always has a quarter of the items on one side.


@cache
def quarter_split(n: int) -> int:
    """T(n) = T(n/4) + T(3n/4) + n, with n/4 rounded down to 1 or more, and nothing to do for one item."""
    if n < 2:
        return 0
    quarter = max(1, n // 4)
    return quarter_split(quarter) + quarter_split(n - quarter) + n
