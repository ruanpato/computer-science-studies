"""How far the numbers of a linear program can move before its optimal basis changes, read in the last tableau."""

from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction

from lp.model import ZERO, total
from lp.simplex import Result


@dataclass(frozen=True)
class Range:
    """None is no limit."""

    low: Fraction | None
    high: Fraction | None


@dataclass(frozen=True)
class Resource:
    """price is how much the objective grows for each unit more on the right side, while that stays in the range."""

    name: str
    used: Fraction
    right: Fraction
    price: Fraction
    range: Range


@dataclass(frozen=True)
class Activity:
    """The point stays optimal while the factor of the variable in the objective stays in the range."""

    name: str
    value: Fraction
    factor: Fraction
    range: Range


def limits(pairs: Iterable[tuple[Fraction, Fraction]]) -> Range:
    """The changes t with value + t * slope >= 0 for every pair, where no value is negative."""
    low: Fraction | None = None
    high: Fraction | None = None
    for value, slope in pairs:
        edge = -value / slope if slope else None
        if edge is not None and slope > 0:
            low = edge if low is None else max(low, edge)
        elif edge is not None:
            high = edge if high is None else min(high, edge)
    return Range(low, high)


def around(centre: Fraction, change: Range) -> Range:
    return Range(
        None if change.low is None else centre + change.low,
        None if change.high is None else centre + change.high,
    )


def resources(result: Result) -> list[Resource]:
    if result.point is None:
        raise ValueError("only an optimal tableau has ranges")
    form, last = result.standard, result.tableau
    found = []
    for i, row in enumerate(form.model.constraints):
        pairs = []
        for k, basic in enumerate(last.basis):
            slope = form.flips[i] * last.rows[k][form.basis[i]]
            pairs.append((last.right[k], slope))
            if form.columns[basic].kind == "artificial":
                pairs.append((last.right[k], -slope))  # it has to stay at zero
        found.append(
            Resource(
                row.name,
                total(row.terms, result.point),
                row.right,
                form.model.sign * result.multipliers[i],
                around(row.right, limits(pairs)),
            )
        )
    return found


def activities(result: Result) -> list[Activity]:
    if result.point is None:
        raise ValueError("only an optimal tableau has ranges")
    form, last = result.standard, result.tableau
    found = []
    for name in form.model.names:
        moved = [
            Fraction(form.model.sign * c.sign) if c.variable == name else ZERO
            for c in form.columns
        ]
        pairs = []
        for j, column in enumerate(form.columns):
            if column.kind != "artificial" and j not in last.basis:
                slope = sum(
                    (
                        moved[basic] * row[j]
                        for basic, row in zip(last.basis, last.rows, strict=True)
                    ),
                    -moved[j],
                )
                pairs.append((last.z[j], slope))
        factor = form.model.objective.get(name, ZERO)
        found.append(
            Activity(name, result.point[name], factor, around(factor, limits(pairs)))
        )
    return found
