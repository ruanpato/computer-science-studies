"""Looks at the rules of a controller: readings that no rule covers, sets that nobody uses, repetition."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from typing import NamedTuple

from fuzzy.language import plain
from fuzzy.model import And, Condition, Controller, Is, evaluate


@dataclass(frozen=True)
class Finding:
    """Something to look at; a serious one leaves the controller without an answer."""

    line: int
    text: str
    serious: bool = False


class Range(NamedTuple):
    """Readings from one corner to another, with or without the corners themselves."""

    low: Fraction
    high: Fraction
    with_low: bool
    with_high: bool

    def __str__(self) -> str:
        low, high = plain(self.low), plain(self.high)
        if self.low == self.high:
            return f"= {low}"
        if self.with_low:
            return f"from {low} to {high}" if self.with_high else f"from {low} to below {high}"
        return f"above {low} up to {high}" if self.with_high else f"between {low} and {high}"


def _range(corners: list[Fraction], first: int, last: int) -> Range:
    """The cells from first to last: an even cell is a corner, an odd one is what is between two of them."""
    low, high = corners[first // 2], corners[(last + 1) // 2]
    return Range(low, high, first % 2 == 0, last % 2 == 0)


def uncovered(controller: Controller) -> list[dict[str, Range]]:
    """The boxes of readings where no rule fires, each with a range for every input.

    Whether a degree is above zero can only change at a corner of a set, so one reading at each corner and
    one between each two of them are enough. Boxes that touch on a whole side are joined.
    """
    corners = [variable.corners() for variable in controller.inputs]
    boxes: list[list[tuple[int, int]]] = []
    for index in product(*(range(2 * len(row) - 1) for row in corners)):
        readings = [
            (row[i // 2] + row[(i + 1) // 2]) / 2 for row, i in zip(corners, index, strict=True)
        ]
        degrees = {
            (variable.name, item.name): item.degree(reading)
            for variable, reading in zip(controller.inputs, readings, strict=True)
            for item in variable.sets
        }
        if not any(evaluate(rule.condition, degrees, min, max) for rule in controller.rules):
            boxes.append([(i, i) for i in index])
    for side in reversed(range(len(corners))):
        boxes = _join(boxes, side)
    return [
        {
            variable.name: _range(row, *ends)
            for variable, row, ends in zip(controller.inputs, corners, box, strict=True)
        }
        for box in sorted(boxes)
    ]


def _join(boxes: list[list[tuple[int, int]]], side: int) -> list[list[tuple[int, int]]]:
    """Joins the boxes that are equal but for one side, on which one starts where the other ends."""
    rest = [(box[:side] + box[side + 1 :], box[side]) for box in boxes]
    joined: list[tuple[list, tuple[int, int]]] = []
    for others, (first, last) in sorted(rest):
        if joined and joined[-1][0] == others and joined[-1][1][1] + 1 == first:
            joined[-1] = others, (joined[-1][1][0], last)
        else:
            joined.append((others, (first, last)))
    return [[*others[:side], ends, *others[side:]] for others, ends in joined]


def describe(box: dict[str, Range]) -> str:
    return " and ".join(f"{name} {place}" for name, place in box.items())


def _terms(condition: Condition) -> list[Is]:
    if isinstance(condition, Is):
        return [condition]
    return [term for part in condition.parts for term in _terms(part)]


def _key(condition: Condition) -> object:
    """The condition without the order of its parts."""
    if isinstance(condition, Is):
        return condition
    return type(condition), frozenset(_key(part) for part in condition.parts)


def check(controller: Controller) -> list[Finding]:
    """The findings, in the order of the lines."""
    findings = []
    seen: dict[object, tuple[int, str]] = {}
    for rule in controller.rules:
        key = _key(rule.condition)
        if key in seen:
            line, output = seen[key]
            text = f"the same condition as line {line}"
            if output == rule.output:
                text += ", with the same conclusion: one of them adds nothing"
            else:
                text += f", which says {output} where this one says {rule.output}"
            findings.append(Finding(rule.line, text))
        seen.setdefault(key, (rule.line, rule.output))
        if isinstance(rule.condition, And):
            names = [term.variable for term in rule.condition.parts if not term.negated]
            for name in sorted({name for name in names if names.count(name) > 1}):
                findings.append(
                    Finding(rule.line, f"asks {name} to be two things at once; the smaller counts")
                )
    used = {
        (term.variable, term.set) for rule in controller.rules for term in _terms(rule.condition)
    }
    used |= {(controller.output.name, rule.output) for rule in controller.rules}
    for variable in (*controller.inputs, controller.output):
        for item in variable.sets:
            if (variable.name, item.name) not in used:
                findings.append(
                    Finding(item.line, f"no rule uses '{variable.name} is {item.name}'")
                )
    for box in uncovered(controller):
        if controller.otherwise is None:
            after = "and there is no 'otherwise'"
        else:
            after = f"and the output is {plain(controller.otherwise)}"
        findings.append(
            Finding(
                controller.output.line,
                f"no rule fires for {describe(box)}, {after}",
                serious=controller.otherwise is None,
            )
        )
    return sorted(findings, key=lambda finding: finding.line)
