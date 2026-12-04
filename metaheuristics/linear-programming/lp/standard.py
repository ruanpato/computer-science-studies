"""The form that the simplex method works on: maximise, only equalities, no negative number on the right, and no
variable below zero."""

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from lp.model import ZERO, Model

ONE = Fraction(1)


@dataclass(frozen=True)
class Column:
    """A variable of the standard form: kind is variable, slack or artificial.

    A column of a variable x stands for x = offset + sign * column, or for a half of x when x has no bounds."""

    name: str
    kind: str
    variable: str = ""
    sign: int = 1


@dataclass(frozen=True)
class Standard:
    model: Model
    columns: Sequence[Column]
    rows: Sequence[Sequence[Fraction]]
    right: Sequence[Fraction]
    costs: Sequence[Fraction]
    basis: Sequence[
        int
    ]  # the column of the identity in each row: a slack, or an artificial variable
    flips: Sequence[int]  # -1 for the rows that were multiplied by -1
    offsets: dict[str, Fraction]  # what was taken from each variable

    @property
    def constant(self) -> Fraction:
        """The part of the objective that the offsets hold."""
        return self.model.sign * self.model.value(self.offsets)

    def point(self, values: Sequence[Fraction]) -> dict[str, Fraction]:
        return {
            name: self.offsets[name] + moved
            for name, moved in self.direction(values).items()
        }

    def direction(self, values: Sequence[Fraction]) -> dict[str, Fraction]:
        moved = dict.fromkeys(self.model.names, ZERO)
        for column, value in zip(self.columns, values, strict=True):
            if column.kind == "variable":
                moved[column.variable] += column.sign * value
        return moved


def standardise(model: Model) -> Standard:
    columns: list[Column] = []
    offsets: dict[str, Fraction] = {}
    taken = set(model.names)

    def fresh(name: str) -> str:
        while name in taken:
            name += "'"
        taken.add(name)
        return name

    caps: list[tuple[str, Fraction]] = []
    for one in model.variables:
        if one.lower is not None:
            offsets[one.name] = one.lower
            name = one.name if one.lower == 0 else fresh(one.name + "'")
            columns.append(Column(name, "variable", one.name))
            if one.upper is not None:
                caps.append((one.name, one.upper - one.lower))
        elif one.upper is not None:
            offsets[one.name] = one.upper
            columns.append(Column(fresh(one.name + "'"), "variable", one.name, -1))
        else:
            offsets[one.name] = ZERO
            columns.append(Column(fresh(one.name + "+"), "variable", one.name))
            columns.append(Column(fresh(one.name + "-"), "variable", one.name, -1))

    lines: list[tuple[dict[str, Fraction], str, Fraction]] = []
    for row in model.constraints:
        moved = sum(
            (factor * offsets[name] for name, factor in row.terms.items()), ZERO
        )
        lines.append((dict(row.terms), row.relation, row.right - moved))
    lines += [({name: ONE}, "<=", room) for name, room in caps]

    structural = len(columns)
    rows: list[list[Fraction]] = []
    right: list[Fraction] = []
    flips: list[int] = []
    relations: list[str] = []
    for terms, relation, edge in lines:
        # A row >= 0 becomes <= 0, whose slack can be in the first basis.
        flip = -1 if edge < 0 or (edge == 0 and relation == ">=") else 1
        if flip < 0 and relation != "=":
            relation = "<=" if relation == ">=" else ">="
        rows.append([flip * c.sign * terms.get(c.variable, ZERO) for c in columns])
        right.append(flip * edge)
        flips.append(flip)
        relations.append(relation)

    basis = [-1] * len(rows)
    for i, relation in enumerate(relations):
        if relation != "=":
            if relation == "<=":
                basis[i] = len(columns)
            columns.append(
                Column(fresh(f"s{i + 1}"), "slack", sign=1 if relation == "<=" else -1)
            )
    for i in range(len(rows)):
        if basis[i] < 0:
            basis[i] = len(columns)
            columns.append(Column(fresh(f"a{i + 1}"), "artificial"))
    whole = [[*row, *[ZERO] * (len(columns) - structural)] for row in rows]
    place = structural
    for i, relation in enumerate(relations):
        if relation != "=":
            whole[i][place] = ONE if relation == "<=" else -ONE
            place += 1
        if columns[basis[i]].kind == "artificial":
            whole[i][basis[i]] = ONE
    costs = [
        model.sign * c.sign * model.objective.get(c.variable, ZERO)
        if c.kind == "variable"
        else ZERO
        for c in columns
    ]
    return Standard(model, columns, whole, right, costs, basis, flips, offsets)
