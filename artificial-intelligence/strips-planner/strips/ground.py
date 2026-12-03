"""From schemas to actions on objects, and from sets of facts to whole numbers.

A state is a whole number with one bit per fact. An action is three of them, and the successor of a state takes
two operations on bits. Facts that no action can change are checked here, once, and are not in the state.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from functools import cached_property
from itertools import product

from strips.model import Action, Fact, Problem, State, call, say


@dataclass(frozen=True)
class Step:
    """An action on objects, as bits: what it needs, what it adds and what it deletes."""

    schema: Action
    arguments: tuple[str, ...]
    needs: int
    adds: int
    deletes: int

    def __str__(self) -> str:
        return call(self.schema.name, self.arguments)

    @property
    def sentence(self) -> str:
        return say(self.schema, self.arguments)


@dataclass(frozen=True)
class Task:
    """A problem ready to be searched. Bit i of a state says whether `facts[i]` is true."""

    facts: tuple[Fact, ...]
    steps: tuple[Step, ...]
    start: int
    goal: int
    constant: State  # true from the start to the end, and left out of the states
    hopeless: tuple[Fact, ...]  # facts of the goal that no action can make true

    @cached_property
    def position(self) -> dict[Fact, int]:
        return {fact: i for i, fact in enumerate(self.facts)}

    @cached_property
    def by_name(self) -> dict[str, Step]:
        return {str(step): step for step in self.steps}

    @property
    def most_goals(self) -> int:
        """The largest number of missing facts of the goal that one action can make true."""
        gains = ((step.adds & ~step.needs & self.goal).bit_count() for step in self.steps)
        return max(gains, default=0)

    def decode(self, state: int) -> State:
        return frozenset(self.facts[i] for i in bits(state))


def bits(number: int) -> Iterator[int]:
    """The positions of the ones of a number, from the lowest."""
    while number:
        low = number & -number
        yield low.bit_length() - 1
        number ^= low


def bindings(
    action: Action, known: dict[str, dict[tuple[str, ...], None]], objects: tuple[str, ...]
):
    """The objects for which every fact that the action needs is known."""

    def extend(i: int, binding: dict[str, str]) -> Iterator[dict[str, str]]:
        if i == len(action.needs):
            free = [name for name in action.parameters if name not in binding]
            for chosen in product(objects, repeat=len(free)):
                yield binding | dict(zip(free, chosen, strict=True))
            return
        need = action.needs[i]
        for arguments in known.get(need.predicate, ()):
            longer = dict(binding)
            if all(
                longer.setdefault(name, value) == value
                for name, value in zip(need.arguments, arguments, strict=True)
            ):
                yield from extend(i + 1, longer)

    for binding in extend(0, {}):
        if all(binding[x] != binding[y] for x, y in action.different):
            yield tuple(binding[name] for name in action.parameters)


def ground(problem: Problem) -> Task:
    """Every action that may be possible after some others, if nothing were ever deleted.

    No other action can happen in a state that the start leads to, because deleting facts never makes an
    action possible: a schema needs facts to be true, and never to be false.
    """
    known: dict[str, dict[tuple[str, ...], None]] = {}
    for fact in problem.start:
        known.setdefault(fact.predicate, {})[fact.arguments] = None
    found: dict[tuple[int, tuple[str, ...]], tuple[list[Fact], ...]] = {}
    growing = True
    while growing:
        growing = False
        for i, action in enumerate(problem.domain.actions):
            for arguments in list(bindings(action, known, problem.objects)):
                if (i, arguments) in found:
                    continue
                growing = True
                binding = dict(zip(action.parameters, arguments, strict=True))
                needs, adds, deletes = (
                    [fact.bind(binding) for fact in part]
                    for part in (action.needs, action.adds, action.deletes)
                )
                # With one object for two parameters a fact can be deleted and added: it stays true.
                found[i, arguments] = needs, adds, [fact for fact in deletes if fact not in adds]
                for fact in adds:
                    known.setdefault(fact.predicate, {})[fact.arguments] = None

    order = {name: i for i, name in enumerate(problem.objects)}
    useful = {
        key: parts
        for key, parts in sorted(
            found.items(), key=lambda item: (item[0][0], [order[name] for name in item[0][1]])
        )
        if parts[2] or any(fact not in parts[0] for fact in parts[1])  # it changes something
    }
    changing = {fact for _, adds, deletes in useful.values() for fact in (*adds, *deletes)}
    constant = frozenset(fact for fact in problem.start if fact not in changing)
    reachable = {Fact(name, arguments) for name, group in known.items() for arguments in group}
    facts = tuple(
        dict.fromkeys(
            fact
            for group in (
                problem.start,
                *(adds for _, adds, _ in useful.values()),
                problem.goal,
            )
            for fact in group
            if fact not in constant
        )
    )
    position = {fact: i for i, fact in enumerate(facts)}

    def encode(group) -> int:
        # A fact that is deleted but never true has no bit, and needs none.
        return sum({1 << position[fact] for fact in group if fact in position})

    return Task(
        facts,
        tuple(
            Step(problem.domain.actions[i], arguments, encode(needs), encode(adds), encode(deletes))
            for (i, arguments), (needs, adds, deletes) in useful.items()
        ),
        encode(problem.start),
        encode(problem.goal),
        constant,
        tuple(fact for fact in problem.goal if fact not in reachable),
    )
