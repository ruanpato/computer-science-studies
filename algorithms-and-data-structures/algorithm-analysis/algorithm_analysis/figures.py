"""The numbers of the Mermaid charts of the concept note, from the same CSV file as the SVG files."""

import math
from dataclasses import dataclass

from algorithm_analysis import recurrences as r
from algorithm_analysis.amortized import appends
from algorithm_analysis.measurements import Measurements, Series, per_search

APPENDS = 33


@dataclass(frozen=True)
class Figure:
    """What is measured is in bars, and what is predicted in lines."""

    name: str
    ticks: tuple[int, ...]
    bars: tuple[tuple[float, ...], ...]
    lines: tuple[tuple[float, ...], ...]

    def mermaid(self) -> list[str]:
        """The lines of the chart that hold numbers."""
        drawn = [("bar", values) for values in self.bars]
        drawn += [("line", values) for values in self.lines]
        return [
            f"    {kind} [{', '.join(f'{value:g}' for value in values)}]"
            for kind, values in drawn
        ]


def rounded(values: list[float], digits: int = 2) -> tuple[float, ...]:
    return tuple(round(value, digits) for value in values)


def figures(measured: Measurements) -> list[Figure]:
    merge, quick = measured["merge random"], measured["quick random"]
    sorted_quick = measured["quick sorted"]
    searches = per_search(measured["binary-insertion random"])
    powers = range(1, 11)
    steps = appends(APPENDS)

    def lgs(series: Series) -> tuple[int, ...]:
        return tuple(r.lg_floor(n) for n in series.sizes)

    return [
        Figure(
            "growth",
            tuple(powers),
            (),
            (
                rounded([math.log2(k) for k in powers]),
                rounded([float(k) for k in powers]),
                rounded([k + math.log2(k) for k in powers]),
                rounded([2.0 * k for k in powers]),
            ),
        ),
        Figure(
            "merge",
            lgs(merge),
            (rounded([value / n for n, value in merge.points]),),
            (
                rounded([r.merge_average(n) / n for n in merge.sizes]),
                rounded([r.merge_best(n) / n for n in merge.sizes]),
            ),
        ),
        Figure(
            "search",
            lgs(searches),
            (rounded(list(searches.values)),),
            (
                rounded([float(r.search_worst(n)) for n in searches.sizes]),
                rounded([float(r.search_best(n)) for n in searches.sizes]),
            ),
        ),
        Figure(
            "quick",
            lgs(quick),
            (rounded([value / n for n, value in quick.points]),),
            (rounded([r.quick_average_solved(n) / n for n in quick.sizes]),),
        ),
        Figure(
            "quick-worst",
            lgs(sorted_quick),
            (rounded([math.log2(value) for value in sorted_quick.values]),),
            (
                rounded(
                    [math.log2(r.quick_worst_solved(n)) for n in sorted_quick.sizes]
                ),
                rounded(
                    [math.log2(r.quick_average_solved(n)) for n in sorted_quick.sizes]
                ),
            ),
        ),
        Figure(
            "array",
            tuple(step.number for step in steps),
            (tuple(step.cost for step in steps),),
            (tuple(step.potential for step in steps),),
        ),
    ]
