"""Estimates of how many actions are left, computed from a state alone."""

from __future__ import annotations

import math
from collections.abc import Callable

from strips.ground import Step, Task, bits

Heuristic = Callable[[int], float]


def goal_count(task: Task) -> Heuristic:
    """The facts of the goal that are missing."""
    return lambda state: (task.goal & ~state).bit_count()


def goal_share(task: Task) -> Heuristic:
    """The missing facts divided by the most that one action can give, rounded up."""
    most = max(task.most_goals, 1)
    return lambda state: -(-(task.goal & ~state).bit_count() // most)


class Relaxation:
    """The problem without deletes: what is true stays true, and everything possible happens at once.

    Layer i holds the facts that appear after i rounds. A fact is in no layer when no sequence of actions, with
    or without deletes, makes it true from the state.
    """

    def __init__(self, task: Task) -> None:
        self.task = task

    def layers(self, state: int) -> list[tuple[int, list[Step]]] | None:
        """New facts and newly possible actions of each round until the goal is there, or None if it never is."""
        goal, reached, waiting, found = self.task.goal, state, self.task.steps, []
        while goal & ~reached:
            ready, later, new = [], [], 0
            for step in waiting:
                if step.needs & ~reached:
                    later.append(step)
                else:
                    ready.append(step)
                    new |= step.adds
            new &= ~reached
            if not new:
                return None
            found.append((new, ready))
            reached |= new
            waiting = later
        return found

    def plan(self, state: int) -> list[tuple[int, Step]] | None:
        """Actions that reach the goal when nothing is deleted, each with its round, or None.

        From the last round to the first, every fact that is still wanted gets one action that gives it, the one
        whose needs appeared earliest, and the needs of that action are wanted in turn.
        """
        layers = self.layers(state)
        if layers is None:
            return None
        level = {i: round_ for round_, (new, _) in enumerate(layers, 1) for i in bits(new)}
        wanted = [0] * (len(layers) + 1)
        for i in bits(self.task.goal & ~state):
            wanted[level[i]] |= 1 << i

        def effort(step: Step) -> int:
            return sum(level[i] for i in bits(step.needs & ~state))

        chosen = []
        for round_ in range(len(layers), 0, -1):
            left = wanted[round_]
            while left:
                fact = left & -left
                step = min((s for s in layers[round_ - 1][1] if s.adds & fact), key=effort)
                chosen.append((round_, step))
                left &= ~step.adds
                for i in bits(step.needs & ~state):
                    wanted[level[i]] |= 1 << i
        return chosen[::-1]


def rounds(task: Task) -> Heuristic:
    """The rounds that the goal takes when nothing is deleted; no plan has fewer actions."""
    relaxation = Relaxation(task)

    def estimate(state: int) -> float:
        layers = relaxation.layers(state)
        return math.inf if layers is None else len(layers)

    return estimate


def relaxed_plan(task: Task) -> Heuristic:
    """The actions of a plan for the problem without deletes."""
    relaxation = Relaxation(task)

    def estimate(state: int) -> float:
        plan = relaxation.plan(state)
        return math.inf if plan is None else len(plan)

    return estimate


HEURISTICS: dict[str, Callable[[Task], Heuristic]] = {
    "goal-count": goal_count,
    "goal-share": goal_share,
    "rounds": rounds,
    "relaxed-plan": relaxed_plan,
}
