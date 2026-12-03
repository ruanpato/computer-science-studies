"""A check of plans that shares nothing with the planner but the files.

It applies the schemas to sets of facts, as they are written, and uses neither the grounded actions, nor the bits,
nor the search.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from strips.model import Action, Fact, Problem, State, call


@dataclass(frozen=True)
class Verdict:
    """The states that a plan goes through, and why it is not a plan, when it is not."""

    states: tuple[State, ...]
    wrong: str = ""
    position: int | None = (
        None  # the action that cannot happen, from 0; None when the goal is what fails
    )

    @property
    def valid(self) -> bool:
        return not self.wrong


def apply(action: Action, arguments: tuple[str, ...], state: State) -> State:
    """The next state. Raises ValueError when the action cannot happen in this one."""
    if len(arguments) != len(action.parameters):
        form = call(action.name, action.parameters)
        raise ValueError(f"{call(action.name, arguments)} must be written as {form}")
    binding = dict(zip(action.parameters, arguments, strict=True))
    for x, y in action.different:
        if binding[x] == binding[y]:
            raise ValueError(f"{x} and {y} cannot both be {binding[x]}")
    missing = [fact for need in action.needs if (fact := need.bind(binding)) not in state]
    if missing:
        raise ValueError(f"it needs {', '.join(map(str, missing))}")
    deleted = {fact.bind(binding) for fact in action.deletes}
    return (state - deleted) | {fact.bind(binding) for fact in action.adds}


def validate(problem: Problem, plan: Iterable[Fact]) -> Verdict:
    """Applies the actions one by one from the start, and checks the goal at the end."""
    states = [frozenset(problem.start)]
    for i, step in enumerate(plan):
        action = problem.domain.action(step.predicate)
        if action is None:
            names = ", ".join(a.name for a in problem.domain.actions)
            return Verdict(
                tuple(states), f"there is no action {step.predicate!r}; there is: {names}", i
            )
        unknown = [name for name in step.arguments if name not in problem.objects]
        if unknown:
            return Verdict(tuple(states), f"there is no object {unknown[0]!r}", i)
        try:
            states.append(apply(action, step.arguments, states[-1]))
        except ValueError as error:
            return Verdict(tuple(states), str(error), i)
    missing = [str(fact) for fact in problem.goal if fact not in states[-1]]
    if missing:
        return Verdict(tuple(states), f"the goal is not there at the end: {', '.join(missing)}")
    return Verdict(tuple(states))
