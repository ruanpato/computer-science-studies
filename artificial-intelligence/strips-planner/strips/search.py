"""Forward search in the states of a task, with the algorithms of the work on search and games."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from searchgames.search import NoSolutionError, a_star, breadth_first

from strips.ground import Step, Task
from strips.heuristics import HEURISTICS

BREADTH_FIRST = "breadth-first"
METHODS = (BREADTH_FIRST, *HEURISTICS)
LIMIT = 200_000


class LimitReached(Exception):
    """Raised when a search has expanded as many states as it may."""


class Space:
    """The states that the start of a task leads to, as the search algorithms see them."""

    def __init__(self, task: Task, limit: int) -> None:
        self.task = task
        self.start = task.start
        self.limit = limit
        self.expanded = 0

    def is_goal(self, state: int) -> bool:
        return not self.task.goal & ~state

    def successors(self, state: int) -> Iterable[tuple[str, int, int]]:
        if self.expanded == self.limit:
            raise LimitReached
        self.expanded += 1
        return [
            (str(step), (state & ~step.deletes) | step.adds, 1)
            for step in self.task.steps
            if not step.needs & ~state
        ]


@dataclass(frozen=True)
class Outcome:
    """A plan, or why there is none, and the work of finding out."""

    steps: tuple[Step, ...] | None
    expanded: int
    generated: int = 0
    stopped: bool = False  # the limit was reached, and nothing is known about a plan


def solve(task: Task, method: str = BREADTH_FIRST, limit: int = LIMIT) -> Outcome:
    """Searches with one of METHODS: breadth-first search, or A* with the heuristic of that name."""
    if task.hopeless:
        return Outcome(None, 0)
    space = Space(task, limit)
    try:
        if method == BREADTH_FIRST:
            result = breadth_first(space)
        else:
            result = a_star(space, HEURISTICS[method](task))
    except NoSolutionError:
        return Outcome(None, space.expanded)
    except LimitReached:
        return Outcome(None, space.expanded, stopped=True)
    steps = tuple(task.by_name[name] for name in result.actions)
    return Outcome(steps, result.expanded, result.generated)


def always_shortest(task: Task, method: str) -> bool:
    """Whether the method gives a shortest plan for this task by construction, and not by luck."""
    if method == "goal-count":
        return task.most_goals <= 1
    return method != "relaxed-plan"
