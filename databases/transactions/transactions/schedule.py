"""Schedules written as r1(A) w2(A) c1: their conflicts, and whether they are serialisable."""

import re
from dataclasses import dataclass
from itertools import combinations

from transactions.locks import find_cycle


@dataclass(frozen=True)
class Operation:
    """kind is r for a read, w for a write, c for a commit and a for an abort."""

    kind: str
    transaction: str
    key: str = ""

    def __str__(self) -> str:
        name = self.transaction.removeprefix("T")
        return f"{self.kind}{name}({self.key})" if self.key else f"{self.kind}{name}"


Schedule = list[Operation]


class ScheduleError(ValueError):
    """A text that is not a schedule."""


def parse_schedule(text: str) -> Schedule:
    schedule: Schedule = []
    ended: set[str] = set()
    for word in text.replace(";", " ").replace(",", " ").split():
        match = re.fullmatch(r"([rw])(\d+)\((\w+)\)|([ca])(\d+)", word)
        if match is None:
            raise ScheduleError(f"{word!r} is not an operation such as r1(A), w2(B), c1 or a2")
        operation = (
            Operation(match[1], f"T{match[2]}", match[3])
            if match[1]
            else Operation(match[4], f"T{match[5]}")
        )
        if operation.transaction in ended:
            raise ScheduleError(f"{word!r} comes after the end of {operation.transaction}")
        if not operation.key:
            ended.add(operation.transaction)
        schedule.append(operation)
    if not schedule:
        raise ScheduleError("the schedule has no operations")
    return schedule


def transactions_of(schedule: Schedule) -> list[str]:
    """The transactions, in the order in which they appear."""
    return list(dict.fromkeys(operation.transaction for operation in schedule))


def conflicts(schedule: Schedule) -> list[tuple[Operation, Operation]]:
    """The pairs of operations whose order matters.

    They are of different transactions, on the same key, and at least one of them writes. What an
    aborted transaction did does not count.
    """
    aborted = {operation.transaction for operation in schedule if operation.kind == "a"}
    accesses = [
        operation
        for operation in schedule
        if operation.key and operation.transaction not in aborted
    ]
    return [
        (first, second)
        for first, second in combinations(accesses, 2)
        if first.key == second.key
        and first.transaction != second.transaction
        and "w" in (first.kind, second.kind)
    ]


def precedence_graph(schedule: Schedule) -> dict[str, list[str]]:
    """An edge from T1 to T2 says that T1 comes before T2 in every serial order like this one."""
    aborted = {operation.transaction for operation in schedule if operation.kind == "a"}
    graph: dict[str, list[str]] = {
        name: [] for name in transactions_of(schedule) if name not in aborted
    }
    for first, second in conflicts(schedule):
        if second.transaction not in graph[first.transaction]:
            graph[first.transaction].append(second.transaction)
    return graph


def serial_order(schedule: Schedule) -> list[str] | None:
    """A serial order with the same conflicts, or None when the schedule is not serialisable."""
    graph = precedence_graph(schedule)
    if find_cycle(graph) is not None:
        return None
    order: list[str] = []
    while len(order) < len(graph):
        order.append(
            next(
                name
                for name in graph
                if name not in order
                and not any(name in graph[other] for other in graph if other not in order)
            )
        )
    return order
