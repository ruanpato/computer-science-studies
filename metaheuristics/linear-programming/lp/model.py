"""A program as it was written: variables with bounds, linear constraints and an objective, all in fractions."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from fractions import Fraction

ZERO = Fraction(0)
RELATIONS = ("<=", ">=", "=")


@dataclass(frozen=True)
class Variable:
    """A bound of None is no bound."""

    name: str
    lower: Fraction | None = ZERO
    upper: Fraction | None = None
    integer: bool = False


@dataclass(frozen=True)
class Constraint:
    name: str
    terms: Mapping[str, Fraction]
    relation: str
    right: Fraction


@dataclass(frozen=True)
class Model:
    name: str
    maximise: bool
    objective: Mapping[str, Fraction]
    variables: Sequence[Variable]
    constraints: Sequence[Constraint]
    goal: str = field(default="objective")

    @property
    def names(self) -> list[str]:
        return [one.name for one in self.variables]

    @property
    def integer(self) -> bool:
        return any(one.integer for one in self.variables)

    @property
    def sign(self) -> int:
        """Minimising f is maximising -f, and the simplex here only maximises."""
        return 1 if self.maximise else -1

    def relaxed(self) -> "Model":
        """The same program without the demand for whole numbers."""
        return replace(
            self, variables=[replace(one, integer=False) for one in self.variables]
        )

    def with_bounds(
        self, bounds: Mapping[str, tuple[Fraction | None, Fraction | None]]
    ) -> "Model":
        return replace(
            self,
            variables=[
                replace(one, lower=bounds[one.name][0], upper=bounds[one.name][1])
                if one.name in bounds
                else one
                for one in self.variables
            ],
        )

    def value(self, point: Mapping[str, Fraction]) -> Fraction:
        return total(self.objective, point)

    def broken(self, point: Mapping[str, Fraction]) -> list[str]:
        """What a point does not respect: an empty list means that it is feasible."""
        wrong = []
        for one in self.variables:
            here = point[one.name]
            if one.lower is not None and here < one.lower:
                wrong.append(f"{one.name} is below {one.lower}")
            if one.upper is not None and here > one.upper:
                wrong.append(f"{one.name} is above {one.upper}")
            if one.integer and here.denominator != 1:
                wrong.append(f"{one.name} is not whole")
        for row in self.constraints:
            if not holds(total(row.terms, point), row.relation, row.right):
                wrong.append(f"{row.name} does not hold")
        return wrong


def total(terms: Mapping[str, Fraction], point: Mapping[str, Fraction]) -> Fraction:
    return sum((factor * point[name] for name, factor in terms.items()), ZERO)


def holds(left: Fraction, relation: str, right: Fraction) -> bool:
    if relation == "<=":
        return left <= right
    if relation == ">=":
        return left >= right
    return left == right
