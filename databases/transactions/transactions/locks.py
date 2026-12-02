"""Shared and exclusive locks, the queues of who waits for them, and deadlocks.

Nothing here depends on threads or on time: the same requests in the same order always have the same
answers.
"""

from dataclasses import dataclass, field
from enum import StrEnum


class Mode(StrEnum):
    SHARED = "S"
    EXCLUSIVE = "X"


@dataclass(frozen=True)
class Request:
    transaction: str
    key: str
    mode: Mode


@dataclass
class Lock:
    """The lock of one key."""

    holders: dict[str, Mode] = field(default_factory=dict)
    queue: list[Request] = field(default_factory=list)  # the first one is served first

    def blockers(self, request: Request, ahead: list[Request]) -> list[str]:
        """Who the request has to wait for: holders, and requests ahead of it in the queue."""
        others = list(self.holders.items()) + [(other.transaction, other.mode) for other in ahead]
        found = []
        for name, mode in others:
            compatible = mode is Mode.SHARED and request.mode is Mode.SHARED
            if name != request.transaction and not compatible and name not in found:
                found.append(name)
        return found


class LockManager:
    """Who holds each lock, and who waits."""

    def __init__(self) -> None:
        self.locks: dict[str, Lock] = {}

    def acquire(self, transaction: str, key: str, mode: Mode) -> bool:
        """Asks for a lock. Returns False when the transaction has to wait for it.

        Who already has a shared lock and asks for an exclusive one goes to the front of the queue:
        nobody behind could be served before it anyway.
        """
        lock = self.locks.setdefault(key, Lock())
        held = lock.holders.get(transaction)
        if held is Mode.EXCLUSIVE or held is mode:
            return True
        request = Request(transaction, key, mode)
        ahead = [] if held is not None else lock.queue
        if not lock.blockers(request, ahead):
            lock.holders[transaction] = mode
            return True
        lock.queue.insert(0 if held is not None else len(lock.queue), request)
        return False

    def release_all(self, transaction: str) -> list[Request]:
        """Gives up every lock and every request of a transaction.

        Returns the requests of others that can now go on, in the order in which they are served.
        """
        served = []
        for key, lock in sorted(self.locks.items()):
            lock.holders.pop(transaction, None)
            lock.queue = [other for other in lock.queue if other.transaction != transaction]
            while lock.queue and not lock.blockers(lock.queue[0], []):
                request = lock.queue.pop(0)
                lock.holders[request.transaction] = request.mode
                served.append(request)
            if not lock.holders:
                del self.locks[key]
        return served

    def waits_for(self) -> dict[str, list[str]]:
        """The graph of who waits for whom."""
        graph: dict[str, list[str]] = {}
        for _, lock in sorted(self.locks.items()):
            for i, request in enumerate(lock.queue):
                graph[request.transaction] = lock.blockers(request, lock.queue[:i])
        return graph


def find_cycle(graph: dict[str, list[str]]) -> list[str] | None:
    """The transactions of a cycle, in order, or None when the graph has none."""
    finished: set[str] = set()

    def visit(name: str, path: list[str]) -> list[str] | None:
        if name in path:
            return path[path.index(name) :]
        if name in finished:
            return None
        for following in graph.get(name, ()):
            cycle = visit(following, [*path, name])
            if cycle is not None:
                return cycle
        finished.add(name)
        return None

    for name in graph:
        cycle = visit(name, [])
        if cycle is not None:
            return cycle
    return None
