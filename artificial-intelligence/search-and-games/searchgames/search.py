"""Breadth-first search and A* over any problem with states, actions, a goal test and step costs.

The two algorithms count their work in the same way. A state is expanded when it has been taken from the
frontier, is not a goal, and its successors are computed; the goal test happens when the state is taken
from the frontier, never when it is generated. `Result.expanded` is that count in every algorithm, which
is what makes the numbers comparable.
"""

from __future__ import annotations

import heapq
from collections import deque
from collections.abc import Callable, Hashable, Iterable
from dataclasses import dataclass
from typing import Protocol, TypeVar

State = TypeVar("State", bound=Hashable)
Heuristic = Callable[[State], float]


class Problem(Protocol[State]):
    """What a search needs to know about a problem."""

    @property
    def start(self) -> State: ...

    def is_goal(self, state: State) -> bool: ...

    def successors(self, state: State) -> Iterable[tuple[str, State, int]]:
        """The actions of a state: the name of each, the state it leads to and its cost (>= 1)."""
        ...


@dataclass(frozen=True)
class Result:
    """A path from the start to a goal, and the work that finding it took."""

    actions: tuple[str, ...]
    states: tuple[Hashable, ...]
    cost: int
    expanded: int
    generated: int
    largest_frontier: int


class NoSolutionError(Exception):
    """Raised when the frontier runs empty before a goal is found."""


def _path(parents: dict, state) -> tuple[tuple[str, ...], tuple]:
    actions, states = [], [state]
    while parents[state] is not None:
        action, state = parents[state]
        actions.append(action)
        states.append(state)
    return tuple(reversed(actions)), tuple(reversed(states))


def breadth_first(problem: Problem) -> Result:
    """Expands the states in the order of their number of actions from the start.

    The path it returns has the fewest actions. That is the cheapest path only when every action costs
    the same; with other costs, `cost` says what the path with the fewest actions costs.
    """
    start = problem.start
    parents: dict = {start: None}
    costs = {start: 0}
    frontier = deque([start])
    expanded, generated, largest = 0, 1, 1
    while frontier:
        state = frontier.popleft()
        if problem.is_goal(state):
            return Result(*_path(parents, state), costs[state], expanded, generated, largest)
        expanded += 1
        for action, successor, cost in problem.successors(state):
            generated += 1
            if successor not in parents:
                parents[successor] = (action, state)
                costs[successor] = costs[state] + cost
                frontier.append(successor)
        largest = max(largest, len(frontier))
    raise NoSolutionError(f"no goal among the {expanded} states that can be reached")


def a_star(problem: Problem, heuristic: Heuristic, weight: float = 1.0) -> Result:
    """Expands the state with the smallest f = g + weight * h first.

    g is the cost of the best path known to the state and h the heuristic. With an admissible heuristic
    and weight 1 the path is a cheapest one; with a weight above 1 its cost is at most `weight` times the
    cheapest. With h = 0 this is uniform-cost search (Dijkstra's algorithm). A state is expanded again
    when a cheaper path to it turns up after its first expansion, and counts again; a consistent heuristic
    never causes that.
    """
    start = problem.start
    parents: dict = {start: None}
    best = {start: 0}
    estimate = heuristic(start)
    # Ties in f go to the smaller h, then to the state generated first, so that a run is repeatable.
    frontier = [(weight * estimate, estimate, 0, 0, start)]
    expanded, generated, largest = 0, 1, 1
    while frontier:
        _, _, _, cost_so_far, state = heapq.heappop(frontier)
        if cost_so_far > best[state]:
            continue  # An entry that a cheaper path has replaced.
        if problem.is_goal(state):
            return Result(*_path(parents, state), cost_so_far, expanded, generated, largest)
        expanded += 1
        for action, successor, cost in problem.successors(state):
            generated += 1
            total = cost_so_far + cost
            if total < best.get(successor, total + 1):
                best[successor] = total
                parents[successor] = (action, state)
                estimate = heuristic(successor)
                entry = (total + weight * estimate, estimate, generated, total, successor)
                heapq.heappush(frontier, entry)
        largest = max(largest, len(frontier))
    raise NoSolutionError(f"no goal among the {expanded} states that can be reached")


def uniform_cost(problem: Problem) -> Result:
    """A* without a heuristic: the cheapest path, whatever the step costs."""
    return a_star(problem, lambda state: 0)


def reachable(problem: Problem) -> dict:
    """Every state that can be reached, with its successors: the state graph in full.

    For small problems and for the tests, which compute exact costs on it.
    """
    graph: dict = {}
    pending = [problem.start]
    while pending:
        state = pending.pop()
        if state in graph:
            continue
        graph[state] = [] if problem.is_goal(state) else list(problem.successors(state))
        pending.extend(successor for _, successor, _ in graph[state])
    return graph


def exact_costs(problem: Problem) -> dict:
    """The cost of the cheapest path from every reachable state to a goal, h*.

    Dijkstra's algorithm from all the goals at once, over the reversed state graph. States from which no
    goal can be reached are absent.
    """
    reverse: dict = {}
    graph = reachable(problem)
    for state, edges in graph.items():
        for _, successor, cost in edges:
            reverse.setdefault(successor, []).append((state, cost))
    costs = {state: 0 for state in graph if problem.is_goal(state)}
    frontier = [(0, i, state) for i, state in enumerate(costs)]
    counter = len(frontier)
    while frontier:
        cost_so_far, _, state = heapq.heappop(frontier)
        if cost_so_far > costs[state]:
            continue
        for previous, cost in reverse.get(state, ()):
            total = cost_so_far + cost
            if total < costs.get(previous, total + 1):
                costs[previous] = total
                counter += 1
                heapq.heappush(frontier, (total, counter, previous))
    return costs
