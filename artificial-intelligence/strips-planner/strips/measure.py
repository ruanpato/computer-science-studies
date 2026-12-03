"""What can be known of a small problem by visiting all its states, and goals taken one at a time."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from strips.ground import Step, Task
from strips.heuristics import Heuristic
from strips.search import Space, solve


def explore(task: Task, limit: int) -> dict[int, list[int]]:
    """Every state that the start leads to, with its successors. Raises LimitReached."""
    space = Space(task, limit)
    graph: dict[int, list[int]] = {}
    pending = [task.start]
    while pending:
        state = pending.pop()
        if state not in graph:
            graph[state] = [successor for _, successor, _ in space.successors(state)]
            pending += graph[state]
    return graph


def distances(task: Task, graph: dict[int, list[int]]) -> dict[int, int]:
    """The fewest actions from each state to the goal, by breadth-first search backwards from all its states."""
    before: dict[int, list[int]] = {state: [] for state in graph}
    for state, successors in graph.items():
        for successor in successors:
            before[successor].append(state)
    frontier = [state for state in graph if not task.goal & ~state]
    found = dict.fromkeys(frontier, 0)
    distance = 0
    while frontier:
        distance += 1
        frontier = list(
            dict.fromkeys(p for state in frontier for p in before[state] if p not in found)
        )
        found.update(dict.fromkeys(frontier, distance))
    return found


@dataclass(frozen=True)
class Quality:
    """A heuristic against the true distances of every state."""

    too_high: int  # states whose estimate is above the distance
    worst: float  # the most that an estimate is above it
    share: float  # the sum of the estimates over the sum of the distances
    jumps: int  # pairs of neighbours whose estimates differ by more than the action between them


def quality(graph: dict[int, list[int]], exact: dict[int, int], heuristic: Heuristic) -> Quality:
    estimates = {state: heuristic(state) for state in graph}
    above = [estimates[state] - distance for state, distance in exact.items()]
    total = sum(exact.values())
    return Quality(
        sum(a > 0 for a in above),
        max(above),
        sum(estimates[state] for state in exact) / total if total else math.nan,
        sum(
            estimates[state] > 1 + estimates[successor]
            for state, successors in graph.items()
            for successor in successors
        ),
    )


@dataclass(frozen=True)
class Turn:
    """A shortest way to make one fact of the goal true, and the facts of the goal that it made false."""

    goal: int  # its bit
    steps: tuple[Step, ...]
    broken: int


def one_at_a_time(task: Task, order: tuple[int, ...], most: int = 10) -> tuple[list[Turn], bool]:
    """Takes the facts of the goal in the given order, each as if it were alone, until all of them are true.

    Returns the turns and whether the goal was reached within `most` of them.
    """
    state, turns = task.start, []
    while task.goal & ~state and len(turns) < most:
        goal = next(bit for bit in order if not state & bit)
        outcome = solve(replace(task, start=state, goal=goal))
        if outcome.steps is None:
            break
        before = state
        for step in outcome.steps:
            state = (state & ~step.deletes) | step.adds
        turns.append(Turn(goal, outcome.steps, task.goal & before & ~state))
    return turns, not task.goal & ~state
