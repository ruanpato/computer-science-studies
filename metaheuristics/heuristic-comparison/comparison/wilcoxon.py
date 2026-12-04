"""Wilcoxon's signed-rank test for paired observations, with its exact distribution and two effect sizes."""

import math
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from statistics import median

ZEROS = ("pratt", "drop")


def midranks(values: Sequence[float]) -> list[float]:
    """The rank of each value, from 1 up. Equal values share the mean of the ranks that they take."""
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start
        while end < len(order) and values[order[end]] == values[order[start]]:
            end += 1
        for place in order[start:end]:
            ranks[place] = (start + 1 + end) / 2
        start = end
    return ranks


@dataclass(frozen=True)
class SignedRanks:
    """The ranks of the sizes of some differences. One without a sign has the rank 0."""

    differences: tuple[float, ...]
    ranks: tuple[float, ...]
    zeros: int

    @property
    def plus(self) -> float:
        """The sum of the ranks of the positive differences."""
        return self._sum(1)

    @property
    def minus(self) -> float:
        """The sum of the ranks of the negative ones."""
        return self._sum(-1)

    def _sum(self, sign: int) -> float:
        pairs = zip(self.differences, self.ranks, strict=True)
        return sum(rank for value, rank in pairs if value * sign > 0)

    @property
    def effect(self) -> float:
        """The rank-biserial correlation: the part of the ranks that says plus, less the part that says minus."""
        total = self.plus + self.minus
        return (self.plus - self.minus) / total if total else 0.0


def signed_ranks(differences: Sequence[float], zeros: str = "pratt") -> SignedRanks:
    """Ranks the differences by their size.

    A difference of zero has no sign and adds to neither sum. With "pratt" it is ranked with the others first, so
    that they keep the ranks above it. With "drop", Wilcoxon's own rule, it is taken away before.
    """
    if zeros not in ZEROS:
        raise ValueError(f"the rule for zeros is pratt or drop, not {zeros}")
    if not all(math.isfinite(value) for value in differences):
        raise ValueError("every difference has to be a finite number")
    ranked = [abs(value) for value in differences if value or zeros == "pratt"]
    ranks = iter(midranks(ranked))
    given = [next(ranks) if value or zeros == "pratt" else 0.0 for value in differences]
    return SignedRanks(
        tuple(differences),
        tuple(
            rank if value else 0.0
            for value, rank in zip(differences, given, strict=True)
        ),
        sum(not value for value in differences),
    )


def distribution(ranks: Sequence[float]) -> list[int]:
    """In how many of the ways to give signs to the ranks the positive ones add up to 0, 1/2, 1, 3/2...

    If the two techniques are equal, each difference is as likely to have one sign as the other, so all the
    2^n ways are equally likely. Adding one rank at a time counts them without listing them.
    """
    counts = [1]
    for rank in ranks:
        step = round(2 * rank)
        if step:
            longer = counts + [0] * step
            for place, count in enumerate(counts):
                longer[place + step] += count
            counts = longer
    return counts


def exact_p(found: SignedRanks) -> Fraction:
    """The part of the ways that are at least as far from the middle as the one that was seen, on either side."""
    counts = distribution(found.ranks)
    smaller = round(2 * min(found.plus, found.minus))
    tail = Fraction(sum(counts[: smaller + 1]), sum(counts))
    return min(Fraction(1), 2 * tail)


def normal_p(found: SignedRanks, continuity: bool = False) -> float:
    """The same with a normal distribution in the place of the exact one, for many differences."""
    # Each rank adds itself or nothing, with probability one half: the variance is a quarter of its square.
    variance = sum(rank * rank for rank in found.ranks) / 4
    if not variance:
        return 1.0
    distance = abs(found.plus - found.minus) / 2
    if continuity:
        distance = max(0.0, distance - 0.5)
    return math.erfc(distance / math.sqrt(2 * variance))


def walsh_averages(differences: Sequence[float]) -> list[float]:
    """The means of every two differences, each one with itself too, in order."""
    values = list(differences)
    return sorted(
        (one + other) / 2 for i, one in enumerate(values) for other in values[i:]
    )


@dataclass(frozen=True)
class Shift:
    """How far apart the pairs are: an estimate, and an interval, or None when there are too few pairs for it."""

    estimate: float
    interval: tuple[float, float] | None


def shift(differences: Sequence[float], level: float = 0.95) -> Shift:
    """The estimate of Hodges and Lehmann, the median of the Walsh averages, and the interval of the test.

    The interval has the shifts that the two-sided test does not reject when they are taken away from every
    difference. Its probability is at least the level when the differences are symmetric around the shift.
    """
    if not differences:
        raise ValueError("there are no differences")
    if not 0 < level < 1:
        raise ValueError(f"the level must be between 0 and 1, not {level:g}")
    averages = walsh_averages(differences)
    size = len(differences)
    counts = distribution(range(1, size + 1))
    # How many averages stay outside at each end: the most whose probability is half of the rest.
    allowed = (1 - Fraction(level).limit_denominator(10**9)) / 2 * 2**size
    outside, reached = 0, 0
    while reached + counts[2 * outside] <= allowed:
        reached += counts[2 * outside]
        outside += 1
    interval = None
    if outside:
        interval = averages[outside - 1], averages[-outside]
    return Shift(median(averages), interval)
