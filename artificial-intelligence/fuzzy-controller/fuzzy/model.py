"""Fuzzy sets, linguistic variables and rules.

The corners of the sets are fractions, so that a reading given as a fraction has an exact degree: the hand
computations of the README and of the tests are done with them. `FuzzySet.sample` is the same function over
an array of floats.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property
from numbers import Real

import numpy as np


@dataclass(frozen=True)
class FuzzySet:
    """A trapezoid with corners a <= b <= c <= d; a triangle is the one with b = c.

    The degree is 0 outside [a, d], 1 on [b, c] and a straight line between. With a = b or c = d that side
    is vertical, and the corner belongs to the top: it is how a set reaches the end of a universe.
    """

    name: str
    corners: tuple[Fraction, Fraction, Fraction, Fraction]
    line: int = 0

    def __post_init__(self) -> None:
        a, b, c, d = self.corners
        if not a <= b <= c <= d:
            raise ValueError("the corners have to be in increasing order")
        if a == d:
            raise ValueError("the first and the last corner are the same, so the set has no width")

    @property
    def shape(self) -> str:
        return "triangle" if self.corners[1] == self.corners[2] else "trapezoid"

    def degree(self, x: Real) -> Real:
        """How much x belongs to the set, from 0 to 1; exact when x is a fraction or an integer."""
        a, b, c, d = self.corners
        if b <= x <= c:
            return Fraction(1)
        if x <= a or x >= d:
            return Fraction(0)
        return (x - a) / (b - a) if x < b else (d - x) / (d - c)

    def sample(self, xs: np.ndarray) -> np.ndarray:
        """The degrees of an array of numbers."""
        a, b, c, d = map(float, self.corners)
        up = (xs - a) / (b - a) if b > a else np.where(xs >= a, 1.0, 0.0)
        down = (d - xs) / (d - c) if d > c else np.where(xs <= d, 1.0, 0.0)
        return np.clip(np.minimum(up, down), 0.0, 1.0)


@dataclass(frozen=True)
class Variable:
    """A quantity with a universe, the interval it lives in, and words for its values: the sets."""

    name: str
    unit: str
    low: Fraction
    high: Fraction
    sets: tuple[FuzzySet, ...]
    line: int = 0

    @cached_property
    def by_name(self) -> dict[str, FuzzySet]:
        return {item.name: item for item in self.sets}

    def clamp(self, x: Real) -> Real:
        """The value of the universe that is the closest to x: a sensor at the end of its scale."""
        return min(max(x, self.low), self.high)

    def grid(self, points: int) -> np.ndarray:
        """Evenly spaced values of the universe, with both ends."""
        return np.linspace(float(self.low), float(self.high), points)

    def corners(self) -> list[Fraction]:
        """The ends of the universe and every corner inside it, in order."""
        inner = {x for item in self.sets for x in item.corners if self.low < x < self.high}
        return sorted(inner | {self.low, self.high})


@dataclass(frozen=True)
class Is:
    """'variable is set', or 'variable is not set'."""

    variable: str
    set: str
    negated: bool = False

    def __str__(self) -> str:
        return f"{self.variable} is {'not ' if self.negated else ''}{self.set}"


@dataclass(frozen=True)
class And:
    parts: tuple[Is, ...]

    def __str__(self) -> str:
        return " and ".join(map(str, self.parts))


@dataclass(frozen=True)
class Or:
    parts: tuple[Is | And, ...]

    def __str__(self) -> str:
        return " or ".join(map(str, self.parts))


Condition = Is | And | Or


def evaluate(condition: Condition, degrees: Mapping, smaller: Callable, larger: Callable):
    """The truth of a condition: 'and' is the smaller, 'or' the larger and 'not' is one minus the degree.

    `degrees` maps (variable, set) to a number or to an array, and `smaller` and `larger` take two of them.
    """
    if isinstance(condition, Is):
        degree = degrees[condition.variable, condition.set]
        return 1 - degree if condition.negated else degree
    combine = smaller if isinstance(condition, And) else larger
    values = [evaluate(part, degrees, smaller, larger) for part in condition.parts]
    result = values[0]
    for value in values[1:]:
        result = combine(result, value)
    return result


@dataclass(frozen=True)
class Rule:
    """If the condition holds to some degree, the output belongs to the set up to that degree."""

    condition: Condition
    output: str
    line: int = 0


@dataclass(frozen=True)
class Controller:
    """The inputs, the output and the rules; `otherwise` is the output when no rule fires."""

    inputs: tuple[Variable, ...]
    output: Variable
    rules: tuple[Rule, ...]
    otherwise: Fraction | None = None
    title: str = ""

    @cached_property
    def by_name(self) -> dict[str, Variable]:
        return {variable.name: variable for variable in self.inputs}

    def rule_text(self, rule: Rule) -> str:
        return f"if {rule.condition} then {self.output.name} is {rule.output}"
