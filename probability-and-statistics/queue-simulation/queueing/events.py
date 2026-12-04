"""The event list: what is going to happen, with the soonest event first.

A discrete-event simulation does not walk through time. It keeps a list of the events that are already known, takes the first
one, moves the clock to it, and lets it add others. Between two events nothing changes, so nothing is computed.
"""

import heapq
import math
from enum import IntEnum
from typing import NamedTuple


class Kind(IntEnum):
    """What happens. At the same instant, the smaller number goes first."""

    DEPARTURE = 0
    ARRIVAL = 1


class Event(NamedTuple):
    """Events compare field by field, and that is the rule for ties: the time, then departures before arrivals, then the
    order in which the events were scheduled. The order number never repeats, so the customer is never compared."""

    time: float
    kind: Kind
    order: int
    customer: int


class EventList:
    """A binary heap: adding an event and taking the first one cost O(log n) for n events in the list."""

    def __init__(self) -> None:
        self._heap: list[Event] = []
        self._scheduled = 0
        self.now = 0.0  # the instant of the last event taken

    def __len__(self) -> int:
        return len(self._heap)

    def schedule(self, time: float, kind: Kind, customer: int) -> None:
        if not self.now <= time < math.inf:
            raise ValueError(
                f"an event at {time:g} cannot be scheduled at {self.now:g}: the clock does not go back"
            )
        heapq.heappush(self._heap, Event(time, kind, self._scheduled, customer))
        self._scheduled += 1

    def next(self) -> Event:
        """Takes the first event and moves the clock to it."""
        event = heapq.heappop(self._heap)
        self.now = event.time
        return event

    def waiting(self) -> list[Event]:
        """The events still in the list, in the order in which they will happen."""
        return sorted(self._heap)
