"""A queue with one line and c equal servers, first come, first served, simulated event by event.

Two kinds of event are enough. An arrival either takes a free server or joins the line. A departure frees a server, which takes
the first of the line. Each service that starts schedules its own departure, and each arrival brings the next one.

The statistics come from two separate accounts, on purpose. The instants of each customer give the waiting times. And the time
spent with 0, 1, 2, ... customers inside gives the lengths of the queue and the use of the servers. Little's law says that the two
accounts agree, so it can be checked.
"""

import heapq
import math
from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass, field

from queueing.events import Event, EventList, Kind


class Simulation:
    """Customers are numbers: 0 is the first of `arrivals`, which are instants in increasing order. The time with each number
    of customers inside is counted from `start` to `end`."""

    def __init__(
        self,
        servers: int,
        arrivals: Sequence[float],
        services: Sequence[float],
        start: float = 0.0,
        end: float = math.inf,
    ) -> None:
        if servers < 1:
            raise ValueError(f"a queue needs 1 or more servers, not {servers}")
        if len(arrivals) != len(services):
            raise ValueError("each customer needs an arrival and a service time")
        self.servers = servers
        self.arrivals = arrivals
        self.services = services
        self.start, self.end = start, end
        self.events = EventList()
        self.line: deque[int] = deque()
        self.free = list(
            range(servers)
        )  # a heap: the free server of least number works
        self.inside = 0
        self.started = [math.nan] * len(arrivals)
        self.finished = [math.nan] * len(arrivals)
        self.server = [-1] * len(arrivals)
        self.time_with = [0.0]  # time_with[n]: how long there were n customers inside
        if len(arrivals) > 0:
            self.events.schedule(arrivals[0], Kind.ARRIVAL, 0)

    @property
    def clock(self) -> float:
        return self.events.now

    def step(self) -> Event:
        """The body of the event loop: take the first event, count the time since the last one, and let the event act."""
        before = self.events.now
        event = self.events.next()
        stay = min(event.time, self.end) - max(before, self.start)
        if stay > 0:
            self.time_with[self.inside] += stay
        if event.kind == Kind.ARRIVAL:
            self._arrive(event.customer)
        else:
            self._depart(event.customer)
        return event

    def run(self) -> "Result":
        """The event loop itself. It ends when nothing else is going to happen, with nobody inside."""
        while len(self.events) > 0:
            self.step()
        return Result(self)

    def _arrive(self, customer: int) -> None:
        self.inside += 1
        if self.inside == len(self.time_with):
            self.time_with.append(0.0)
        if self.free:
            self._serve(customer, heapq.heappop(self.free))
        else:
            self.line.append(customer)
        if customer + 1 < len(self.arrivals):
            self.events.schedule(
                self.arrivals[customer + 1], Kind.ARRIVAL, customer + 1
            )

    def _depart(self, customer: int) -> None:
        self.inside -= 1
        self.finished[customer] = self.clock
        if self.line:
            self._serve(self.line.popleft(), self.server[customer])
        else:
            heapq.heappush(self.free, self.server[customer])

    def _serve(self, customer: int, server: int) -> None:
        self.server[customer] = server
        self.started[customer] = self.clock
        self.events.schedule(
            self.clock + self.services[customer], Kind.DEPARTURE, customer
        )


@dataclass
class Result:
    """What a finished simulation saw. An average over no customer, or over no time, is not a number."""

    simulation: Simulation
    waits: list[float] = field(init=False)
    sojourns: list[float] = field(init=False)

    def __post_init__(self) -> None:
        one = self.simulation
        self.waits = [s - a for s, a in zip(one.started, one.arrivals, strict=True)]
        self.sojourns = [f - a for f, a in zip(one.finished, one.arrivals, strict=True)]

    @property
    def observed(self) -> float:
        """How much time was counted."""
        return math.fsum(self.simulation.time_with)

    def time_average(self, values: Sequence[float]) -> float:
        """The average over time of a number that is values[n] while there are n customers inside."""
        times = self.simulation.time_with
        if not self.observed > 0:
            return math.nan
        return (
            math.fsum(v * t for v, t in zip(values, times, strict=True)) / self.observed
        )

    @property
    def number_inside(self) -> float:
        return self.time_average(range(len(self.simulation.time_with)))

    @property
    def queue_length(self) -> float:
        c = self.simulation.servers
        return self.time_average(
            [max(0, n - c) for n in range(len(self.simulation.time_with))]
        )

    @property
    def utilisation(self) -> float:
        """The share of the time of the servers that they spent working."""
        c = self.simulation.servers
        return self.time_average(
            [min(n, c) / c for n in range(len(self.simulation.time_with))]
        )


def mean(values: Sequence[float]) -> float:
    return math.fsum(values) / len(values) if len(values) > 0 else math.nan


def simulate(
    servers: int,
    arrivals: Sequence[float],
    services: Sequence[float],
    start: float = 0.0,
    end: float = math.inf,
) -> Result:
    return Simulation(servers, arrivals, services, start, end).run()
