"""The waiting times again, without events: two old recursions, as a second opinion on the event loop.

They give the waits and nothing else. The one for a single server works on whole arrays, so it can run thousands of queues at once.
"""

import heapq
from collections.abc import Sequence

import numpy as np


def lindley(gaps: np.ndarray, services: np.ndarray) -> np.ndarray:
    """The waits of a queue with one server, for each row. `gaps[..., n]` is the time between the customers n - 1 and n, and the
    first one, before which there is nobody, is not used.

    The wait of a customer is the wait of the one ahead, plus that service, minus the gap, or 0 if that is below 0. So the waits are
    a sum of steps that is pushed back to 0 whenever it goes below, and that is the sum minus its least value so far.
    """
    steps = np.empty_like(services)
    steps[..., 0] = 0.0
    steps[..., 1:] = services[..., :-1] - gaps[..., 1:]
    path = np.cumsum(steps, axis=-1)
    return path - np.minimum.accumulate(path, axis=-1)


def kiefer_wolfowitz(
    servers: int, arrivals: Sequence[float], services: Sequence[float]
) -> list[float]:
    """The waits with any number of servers: a heap with the instant at which each server will be free of all who came before.
    A customer takes the earliest one."""
    free = [0.0] * servers
    waits = []
    for arrival, service in zip(arrivals, services, strict=True):
        start = max(arrival, free[0])
        heapq.heapreplace(free, start + service)
        waits.append(start - arrival)
    return waits
