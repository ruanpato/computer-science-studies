"""The simplex method on a tableau of fractions, in two phases.

The z row holds z_j - c_j for each column j, so a basis is optimal when no entry of it is negative."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from fractions import Fraction

from lp.model import ZERO, Model
from lp.standard import Standard, standardise

RULES = ("bland", "largest")


@dataclass
class Tableau:
    rows: list[list[Fraction]]
    right: list[Fraction]
    basis: list[int]
    z: list[Fraction]
    value: Fraction

    def copy(self) -> "Tableau":
        return Tableau(
            [list(row) for row in self.rows],
            list(self.right),
            list(self.basis),
            list(self.z),
            self.value,
        )

    def price(self, costs: Sequence[Fraction]) -> None:
        """Writes the z row of these costs for the basis of now."""
        used = [costs[column] for column in self.basis]
        self.z = [
            sum((c * row[j] for c, row in zip(used, self.rows, strict=True) if c), ZERO)
            - cost
            for j, cost in enumerate(costs)
        ]
        self.value = sum((c * b for c, b in zip(used, self.right, strict=True)), ZERO)

    def pivot(self, leaving: int, entering: int) -> None:
        """Makes the entering column a column of the identity, with its 1 in the leaving row."""
        pivot = self.rows[leaving][entering]
        row = [value / pivot if value else value for value in self.rows[leaving]]
        edge = self.right[leaving] / pivot
        self.rows[leaving], self.right[leaving] = row, edge
        for i, other in enumerate(self.rows):
            factor = other[entering]
            if i != leaving and factor:
                self.rows[i] = [
                    a - factor * b if b else a for a, b in zip(other, row, strict=True)
                ]
                self.right[i] -= factor * edge
        factor = self.z[entering]
        self.z = [a - factor * b if b else a for a, b in zip(self.z, row, strict=True)]
        self.value -= factor * edge
        self.basis[leaving] = entering

    def values(self) -> list[Fraction]:
        """The value of every column: the right side for the basis, and zero for the others."""
        found = [ZERO] * len(self.z)
        for column, value in zip(self.basis, self.right, strict=True):
            found[column] = value
        return found


@dataclass(frozen=True)
class Step:
    """A tableau, and what was decided on it. kind is pivot, remove, optimal, feasible, infeasible, unbounded or cycle."""

    phase: int
    kind: str
    tableau: Tableau
    entering: int | None = None
    leaving: int | None = None
    ratios: Sequence[Fraction | None] = ()


@dataclass
class Result:
    """status is optimal, infeasible, unbounded or cycling.

    multipliers has a number for each constraint of the model, for the objective turned into a maximum. With an optimum
    they prove that nothing is better, and without a feasible point that there is none; see certificate."""

    status: str
    standard: Standard
    tableau: Tableau
    pivots: list[int]  # of each phase
    point: dict[str, Fraction] | None = None
    value: Fraction | None = None
    multipliers: list[Fraction] = field(default_factory=list)
    ray: dict[str, Fraction] | None = None
    cycle: int = 0


def solve(
    model: Model,
    rule: str = "bland",
    watch: Callable[[Step], None] | None = None,
) -> Result:
    """Solves the program without the demand for whole numbers."""
    if rule not in RULES:
        raise ValueError(f"the rule is one of {', '.join(RULES)}, not {rule}")
    form = standardise(model)
    tableau = Tableau(
        [list(row) for row in form.rows], list(form.right), list(form.basis), [], ZERO
    )
    artificial = [column.kind == "artificial" for column in form.columns]
    pivots = [0, 0]

    def note(phase: int, kind: str, *more: object) -> None:
        if watch:
            watch(Step(phase, kind, tableau.copy(), *more))  # type: ignore[arg-type]

    def improve(phase: int) -> tuple[str, int]:
        """Pivots until the z row says to stop, and returns why, with the column or the length of the cycle."""
        seen: dict[tuple[int, ...], int] = {}
        while True:
            if phase == 1 and tableau.value == 0:
                return "feasible", 0
            if rule == "largest":
                basis = tuple(sorted(tableau.basis))
                if basis in seen:
                    return "cycle", len(seen) - seen[basis]
                seen[basis] = len(seen)
            entering = enter(tableau.z, artificial, rule)
            if entering is None:
                return "optimal", 0
            ratios = [
                b / row[entering] if row[entering] > 0 else None
                for row, b in zip(tableau.rows, tableau.right, strict=True)
            ]
            if all(ratio is None for ratio in ratios):
                return "unbounded", entering
            least = min(ratio for ratio in ratios if ratio is not None)
            leaving = min(
                (i for i, ratio in enumerate(ratios) if ratio == least),
                key=lambda i: tableau.basis[i],
            )
            note(phase, "pivot", entering, leaving, ratios)
            tableau.pivot(leaving, entering)
            pivots[phase - 1] += 1

    def duals(shift: int) -> list[Fraction]:
        """The multiplier of each constraint, read in the columns that began as the identity."""
        return [
            form.flips[i]
            * (tableau.z[form.basis[i]] - (shift if artificial[form.basis[i]] else 0))
            for i in range(len(model.constraints))
        ]

    def cycling(length: int) -> Result:
        return Result("cycling", form, tableau, pivots, cycle=length)

    if any(artificial):
        tableau.price([Fraction(-1 if made else 0) for made in artificial])
        why, length = improve(1)
        if why == "cycle":
            note(1, "cycle")
            return cycling(length)
        if tableau.value < 0:
            note(1, "infeasible")
            return Result("infeasible", form, tableau, pivots, multipliers=duals(1))
        note(1, "feasible")
        for i, column in enumerate(tableau.basis):
            if artificial[column]:
                # Its value is zero, so any other column of the row may take its place. A row with none is redundant.
                entering = next(
                    (
                        j
                        for j, entry in enumerate(tableau.rows[i])
                        if entry and not artificial[j]
                    ),
                    None,
                )
                if entering is not None:
                    note(1, "remove", entering, i)
                    tableau.pivot(i, entering)
                    pivots[0] += 1

    tableau.price(form.costs)
    why, where = improve(2)
    if why == "cycle":
        note(2, "cycle")
        return cycling(where)
    values = tableau.values()
    point = form.point(values)
    if why == "unbounded":
        note(2, "unbounded", where)
        ray = [ZERO] * len(values)
        ray[where] = Fraction(1)
        for column, row in zip(tableau.basis, tableau.rows, strict=True):
            ray[column] = -row[where]
        return Result(
            "unbounded", form, tableau, pivots, point, ray=form.direction(ray)
        )
    note(2, "optimal")
    return Result("optimal", form, tableau, pivots, point, model.value(point), duals(0))


def enter(z: Sequence[Fraction], barred: Sequence[bool], rule: str) -> int | None:
    """Bland takes the first column that improves, and the rule of the largest coefficient the most negative one."""
    better = [j for j, entry in enumerate(z) if entry < 0 and not barred[j]]
    if not better:
        return None
    return better[0] if rule == "bland" else min(better, key=lambda j: z[j])
