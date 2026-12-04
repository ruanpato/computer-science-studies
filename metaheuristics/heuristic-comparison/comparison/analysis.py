"""The analysis of plan.toml: Friedman's test, and then every pair of techniques with Holm's correction."""

import math
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations

from comparison.correction import holm
from comparison.experiment import Experiment, Instance, log_ratios
from comparison.friedman import Friedman, friedman
from comparison.wilcoxon import Shift, SignedRanks, exact_p, shift, signed_ranks


@dataclass(frozen=True)
class Pair:
    """Two techniques, the one with the smaller mean rank first."""

    better: str
    worse: str
    ranks: SignedRanks  # of the logarithms of better / worse, so that minus is for the better one
    p: Fraction
    adjusted: Fraction
    shift: Shift  # of the same logarithms, with an interval that is right for all the pairs together
    different: bool

    @property
    def effect(self) -> float:
        """The rank-biserial correlation, from 1, when the better one is shorter everywhere, to -1."""
        return -self.ranks.effect

    @property
    def wins(self) -> tuple[int, int, int]:
        """On how many instances the better one is shorter, as long, and longer."""
        values = self.ranks.differences
        return (
            sum(value < 0 for value in values),
            self.ranks.zeros,
            sum(value > 0 for value in values),
        )


@dataclass(frozen=True)
class Analysis:
    techniques: tuple[str, ...]  # from the smallest mean rank to the largest
    mean_ranks: dict[str, float]
    friedman: Friedman
    pairs: tuple[Pair, ...]  # from the smallest p-value to the largest
    level: float

    def pair(self, one: str, other: str) -> Pair:
        return next(p for p in self.pairs if {p.better, p.worse} == {one, other})

    def groups(self, apart: float | None = None) -> list[tuple[str, ...]]:
        """The longest runs of techniques, in the order of their ranks, in which no pair was found different.

        With a critical difference, two techniques differ when their mean ranks are that far apart.
        """

        def differ(one: str, other: str) -> bool:
            if apart is None:
                return self.pair(one, other).different
            return abs(self.mean_ranks[one] - self.mean_ranks[other]) >= apart

        order = self.techniques
        found: list[tuple[int, int]] = []
        for start in range(len(order)):
            end = start + 1
            while end < len(order) and not any(
                differ(one, order[end]) for one in order[start:end]
            ):
                end += 1
            if end - start > 1 and (not found or end > found[-1][1]):
                found.append((start, end))
        return [order[start:end] for start, end in found]


def analyse(
    experiment: Experiment,
    instances: Sequence[Instance] | None = None,
    summary: str | None = None,
    zeros: str | None = None,
) -> Analysis:
    """The analysis of the plan, or of it with one of its choices changed."""
    plan = experiment.plan
    table = experiment.summaries(instances, summary)
    return analyse_table(plan.techniques, table, plan.level, zeros or plan.zeros)


def analyse_table(
    names: Sequence[str], table: Sequence[Sequence[float]], level: float, zeros: str
) -> Analysis:
    """The same for any table of costs, with one row per instance and one column per technique."""
    whole = friedman(table)
    columns = dict(zip(names, zip(*table, strict=True), strict=True))
    mean_ranks = dict(zip(names, whole.ranks, strict=True))
    order = sorted(names, key=mean_ranks.__getitem__)
    couples = list(combinations(order, 2))
    ratios = [log_ratios(columns[one], columns[other]) for one, other in couples]
    ranked = [signed_ranks(values, zeros) for values in ratios]
    p_values = [exact_p(found) for found in ranked]
    adjusted = holm(p_values)
    together = 1 - level / len(couples)
    pairs = [
        Pair(
            *couple,
            ranks,
            p,
            corrected,
            shift(values, together),
            # Friedman's test comes first: without it no pair is looked at.
            whole.p <= level and corrected <= level,
        )
        for couple, values, ranks, p, corrected in zip(
            couples, ratios, ranked, p_values, adjusted, strict=True
        )
    ]
    pairs.sort(key=lambda pair: (pair.p, -abs(pair.shift.estimate)))
    return Analysis(tuple(order), mean_ranks, whole, tuple(pairs), level)


def exponent(p: Fraction | float) -> str:
    """A p-value with two digits, also when it is very small."""
    value = float(p)
    if value == 0 or math.isnan(value):
        return f"{value:g}"
    return f"{value:.2g}" if value < 0.001 else f"{value:.4f}"
