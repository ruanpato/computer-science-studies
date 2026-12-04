"""Friedman's test for several techniques on the same instances, and the critical difference of Nemenyi."""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from comparison.wilcoxon import midranks


def chi_square_tail(value: float, freedom: int) -> float:
    """The probability that a chi-square variable with some degrees of freedom is at least the value.

    For a whole number of degrees it is a finite sum: of Poisson terms for an even number, and the tail of the
    normal and some more terms for an odd one.
    """
    if freedom < 1:
        raise ValueError(f"there is no chi-square with {freedom} degrees of freedom")
    if value <= 0:
        return 1.0
    half = value / 2
    if freedom % 2 == 0:
        total, term, start = 0.0, math.exp(-half), 1.0
    else:
        total = math.erfc(math.sqrt(half))
        term = math.exp(-half) * math.sqrt(half) / math.gamma(1.5)
        start = 1.5
    for step in range(freedom // 2):
        total += term
        term *= half / (start + step)
    return total


@dataclass(frozen=True)
class Friedman:
    """What the test finds in a table with one row per instance and one column per technique."""

    blocks: int
    ranks: tuple[
        float, ...
    ]  # the mean rank of each column, with 1 for the smallest value of a row
    statistic: float
    p: float

    @property
    def agreement(self) -> float:
        """Kendall's W: 1 when every row has the same order, and 0 when the mean ranks are all the same."""
        return self.statistic / (self.blocks * (len(self.ranks) - 1))


def friedman(table: Sequence[Sequence[float]]) -> Friedman:
    """Ranks each row and asks if the mean ranks of the columns could be so far apart by luck.

    Equal values in a row share their ranks, and the statistic is divided by what that takes from its variance.
    """
    blocks = len(table)
    columns = len(table[0]) if table else 0
    if blocks < 2 or columns < 3:
        raise ValueError("Friedman's test needs at least 2 rows and 3 columns")
    if any(len(row) != columns for row in table):
        raise ValueError("every row needs the same number of columns")
    rows = [midranks(row) for row in table]
    means = [math.fsum(column) / blocks for column in zip(*rows, strict=True)]
    middle = (columns + 1) / 2
    between = blocks * math.fsum((mean - middle) ** 2 for mean in means)
    # The variance of the ranks of a row, summed over the rows: columns * (columns + 1) / 12 for each one
    # without ties.
    within = math.fsum((rank - middle) ** 2 for row in rows for rank in row)
    statistic = blocks * (columns - 1) * between / within if within else 0.0
    p = chi_square_tail(statistic, columns - 1)
    return Friedman(blocks, tuple(means), statistic, p)


def range_probability(size: float, count: int) -> float:
    """The probability that the largest and the smallest of some standard normal numbers are at most this far apart.

    If the smallest is z, the others are between z and z + size, which is integrated over z by Simpson's rule.
    """

    def below(x: float) -> float:
        return math.erfc(-x / math.sqrt(2)) / 2

    def integrand(z: float) -> float:
        density = math.exp(-z * z / 2) / math.sqrt(2 * math.pi)
        return count * density * (below(z + size) - below(z)) ** (count - 1)

    low, high, steps = -9.0 - size, 9.0, 2000
    width = (high - low) / steps
    total = integrand(low) + integrand(high)
    for i in range(1, steps):
        total += integrand(low + i * width) * (4 if i % 2 else 2)
    return total * width / 3


def critical_difference(columns: int, blocks: int, level: float = 0.05) -> float:
    """How far apart two mean ranks have to be for the test of Nemenyi."""
    if columns < 2 or blocks < 1 or not 0 < level < 1:
        raise ValueError("it takes 2 columns, 1 row and a level between 0 and 1")
    low, high = 0.0, 20.0
    for _ in range(60):
        middle = (low + high) / 2
        if range_probability(middle, columns) < 1 - level:
            low = middle
        else:
            high = middle
    return low / math.sqrt(2) * math.sqrt(columns * (columns + 1) / (6 * blocks))
