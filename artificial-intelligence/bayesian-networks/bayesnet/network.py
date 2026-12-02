"""A Bayesian network: variables with a few states, arrows between them and one table for each variable.

The table of a variable X says how X behaves once its parents are known, P(X | parents). The probability of a complete
state of the world is the product of one number from each table.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field

import numpy as np

TOLERANCE = 1e-9

# What is known: the index of the state of each observed variable.
Evidence = Mapping[str, int]


class NetworkError(ValueError):
    """Something is wrong with a network or with a question about it. The message says what to change."""


@dataclass(frozen=True)
class Variable:
    """One node. table[i, j, ..., k] = P(this variable is in state k | its parents are in states i, j, ...)."""

    name: str
    states: tuple[str, ...]
    parents: tuple[str, ...]
    table: np.ndarray


@dataclass(frozen=True)
class Network:
    name: str
    variables: tuple[Variable, ...]  # every parent comes before its children
    about: str = ""
    index: dict[str, Variable] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        variables = {one.name: one for one in self.variables}
        if not variables:
            raise NetworkError("a network needs at least one variable")
        if len(variables) != len(self.variables):
            raise NetworkError("two variables have the same name")
        for one in self.variables:
            check_variable(one, variables)
            table = np.array(one.table, dtype=float)
            table.setflags(write=False)
            object.__setattr__(one, "table", table)
        order = topological_order({one.name: one.parents for one in self.variables})
        object.__setattr__(self, "variables", tuple(variables[name] for name in order))
        object.__setattr__(self, "index", {name: variables[name] for name in order})

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(self.index)

    def __getitem__(self, name: str) -> Variable:
        if name not in self.index:
            raise NetworkError(
                f"the network {self.name} has no variable {name!r}; it has {', '.join(self.names)}"
            )
        return self.index[name]

    def size(self, name: str) -> int:
        return len(self[name].states)

    def children(self, name: str) -> tuple[str, ...]:
        self[name]
        return tuple(one.name for one in self.variables if name in one.parents)

    def blanket(self, name: str) -> tuple[str, ...]:
        """The Markov blanket: parents, children and the other parents of the children.

        Given these, nothing else in the network says anything more about the variable.
        """
        near = set(self[name].parents)
        for child in self.children(name):
            near |= {child, *self[child].parents}
        return tuple(other for other in self.names if other in near - {name})

    def ancestors(self, names: Iterable[str]) -> set[str]:
        """The variables given, their parents, the parents of these, and so on."""
        found: set[str] = set()
        waiting = list(names)
        while waiting:
            name = waiting.pop()
            if name not in found:
                found.add(name)
                waiting.extend(self[name].parents)
        return found

    def evidence(self, states: Mapping[str, str]) -> dict[str, int]:
        """The evidence with state names, as indices."""
        return {name: self.state(name, state) for name, state in states.items()}

    def state(self, name: str, state: str) -> int:
        states = self[name].states
        if state not in states:
            raise NetworkError(
                f"{name} has no state {state!r}; it has {', '.join(states)}"
            )
        return states.index(state)

    def worlds(self, names: Iterable[str] | None = None) -> int:
        """How many combinations of states there are, as an exact whole number."""
        count = 1
        for name in self.names if names is None else names:
            count *= self.size(name)
        return count

    def numbers(self) -> int:
        """How many probabilities the tables hold, leaving out the last of each row, which the others decide."""
        return sum(
            one.table.size // len(one.states) * (len(one.states) - 1)
            for one in self.variables
        )

    def probability(self, world: Mapping[str, int]) -> float:
        """The probability of one complete state of the world: one number from each table, multiplied."""
        result = 1.0
        for one in self.variables:
            row = tuple(world[parent] for parent in one.parents)
            result *= float(one.table[(*row, world[one.name])])
        return result


def check_variable(one: Variable, variables: Mapping[str, Variable]) -> None:
    """The states, the parents and every row of the table of one variable."""
    if len(one.states) < 2:
        raise NetworkError(f"{one.name} needs at least two states")
    if len(set(one.states)) != len(one.states):
        raise NetworkError(f"{one.name} has the same state twice")
    if len(set(one.parents)) != len(one.parents):
        raise NetworkError(f"{one.name} has the same parent twice")
    for parent in one.parents:
        if parent not in variables:
            raise NetworkError(f"{one.name} has an unknown parent, {parent!r}")
    shape = tuple(len(variables[name].states) for name in one.parents)
    shape += (len(one.states),)
    table = np.asarray(one.table, dtype=float)
    if table.shape != shape:
        raise NetworkError(
            f"the table of {one.name} has shape {table.shape}, but it needs {shape}"
        )
    for row in np.ndindex(shape[:-1]):
        given = [variables[p].states[i] for p, i in zip(one.parents, row, strict=True)]
        check_row(one.name, given, table[row])


def check_row(name: str, given: Sequence[str], row: Sequence[float]) -> None:
    """One row of a table is a distribution. A wrong one is never scaled in silence: the mistake may be anywhere in it."""
    where = f"the table of {name}" + (f", row '{' '.join(given)}'" if given else "")
    values = np.asarray(row, dtype=float)
    if not (np.isfinite(values).all() and (values >= 0).all() and (values <= 1).all()):
        raise NetworkError(
            f"{where}: every number must be between 0 and 1, not {' '.join(f'{v:g}' for v in values)}"
        )
    total = float(values.sum())
    if abs(total - 1) > TOLERANCE:
        raise NetworkError(f"{where}: the probabilities add up to {total:.10g}, not 1")


def topological_order(parents: Mapping[str, Sequence[str]]) -> list[str]:
    """An order with every parent before its children, as close as possible to the order given.

    Take the first variable whose parents are all placed, and repeat. When none is left to take, the ones that remain
    hold a cycle, and following parents from any of them walks into it.
    """
    order: list[str] = []
    placed: set[str] = set()
    waiting = list(parents)
    while waiting:
        ready = next((n for n in waiting if placed.issuperset(parents[n])), None)
        if ready is None:
            raise NetworkError(
                f"the arrows go round in a cycle: {' -> '.join(find_cycle(parents, waiting))}"
            )
        order.append(ready)
        placed.add(ready)
        waiting.remove(ready)
    return order


def find_cycle(parents: Mapping[str, Sequence[str]], stuck: Sequence[str]) -> list[str]:
    """A cycle, in the direction of the arrows, among variables that cannot be put in order."""
    path = [stuck[0]]
    while True:
        previous = next(name for name in parents[path[-1]] if name in stuck)
        if previous in path:
            return [previous, *reversed(path[path.index(previous) :])]
        path.append(previous)
