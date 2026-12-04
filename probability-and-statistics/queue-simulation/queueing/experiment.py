"""Simulations that can be compared with the theory: after a warm-up, repeated, and with an interval.

Two things spoil the obvious way, one long run and the average of its waits. The queue opens empty, so the first customers wait less
than the steady state says. And neighbours wait alike, so a thousand waits in a row know much less than a thousand waits. Here each
replication throws its beginning away, gives one number per measure, and starts again from other random numbers. Those numbers are
independent, and the t interval was made for them.
"""

import math
from dataclasses import dataclass
from functools import cache

import numpy as np

from montecarlo.distributions import Exponential
from montecarlo.intervals import centre_and_half, t_value
from queueing import services, theory
from queueing.engine import Result, mean, simulate
from queueing.services import Service
from queueing.theory import Measures

# The warm-up: how many times the memory of the empty beginning has to fade by a factor e.
WARM_UP = 5.0
# A right program is rejected with this probability, in each comparison of a test.
FAILURE = 1e-6
MOST_CUSTOMERS = 5_000_000  # of one run


@dataclass(frozen=True)
class Queue:
    """Poisson arrivals, one line and `servers` equal servers."""

    arrival_rate: float
    law: str = "exponential"
    service_rate: float = 1.0
    servers: int = 1

    def __post_init__(self) -> None:
        theory.check_rates(self.arrival_rate, self.service_rate, self.servers)
        if self.law not in services.LAWS:
            raise ValueError(f"the service times are one of {', '.join(services.LAWS)}")

    @property
    def service(self) -> Service:
        return services.LAWS[self.law](1 / self.service_rate)

    @property
    def load(self) -> float:
        return self.arrival_rate / self.service_rate / self.servers

    @property
    def name(self) -> str:
        return f"M/{services.LETTERS[self.law]}/{self.servers}"

    @property
    def relaxation(self) -> float:
        """The time in which the memory of the beginning fades by a factor e, roughly, when the line is what remembers.

        For M/M/1 it is 1 / (sqrt(mu) - sqrt(lam))^2. With c servers c mu takes the place of mu. Service times with more or less
        luck than the exponential stretch or shorten it by (1 + variation) / 2.
        """
        if self.load >= 1:
            return math.inf
        together = math.sqrt(self.servers * self.service_rate)
        gap = (together - math.sqrt(self.arrival_rate)) ** 2
        return (1 + self.service.variation) / 2 / gap if gap > 0 else math.inf

    @property
    def warm_up(self) -> float:
        """WARM_UP times a service and a relaxation time: the customers in service are part of the memory too."""
        return WARM_UP * (1 / self.service_rate + self.relaxation)

    @property
    def theory(self) -> Measures:
        if self.law == "exponential":
            return theory.mmc(self.arrival_rate, self.service_rate, self.servers)
        if self.servers > 1 and self.load < 1:
            raise ValueError(
                f"there is no formula for {self.name}; use one server, or exponential service times"
            )
        one = self.service
        return theory.mg1(self.arrival_rate, one.mean, services.second_moment(one))


def queue_at(
    load: float, law: str = "exponential", service_rate: float = 1.0, servers: int = 1
) -> Queue:
    if not load > 0:
        raise ValueError(f"a load must be above 0, not {load:g}")
    return Queue(load * servers * service_rate, law, service_rate, servers)


def streams(seed: int | np.random.SeedSequence) -> list[np.random.Generator]:
    """One generator for the arrivals and one for the services, so that two queues that differ in one of them share the other."""
    root = (
        seed
        if isinstance(seed, np.random.SeedSequence)
        else np.random.SeedSequence(seed)
    )
    return [np.random.default_rng(child) for child in root.spawn(2)]


def draw(
    queue: Queue, warm_up: float, customers: int, seed: int | np.random.SeedSequence
) -> tuple[np.ndarray, np.ndarray, int]:
    """The arrivals and the services of one replication, and the number of the first customer after the warm-up.

    They go on until `customers` have come after the warm-up, and until the instant in which that many come on average.
    """
    coming, working = streams(seed)
    gap = Exponential(queue.arrival_rate)
    end = warm_up + customers / queue.arrival_rate
    block = int(queue.arrival_rate * end + 5 * math.sqrt(queue.arrival_rate * end)) + 10
    arrivals = np.cumsum(gap.sample(block, coming))
    while True:
        first = int(np.searchsorted(arrivals, warm_up))
        needed = max(first + customers, int(np.searchsorted(arrivals, end)) + 1)
        if needed <= len(arrivals):
            break
        more = arrivals[-1] + np.cumsum(gap.sample(block, coming))
        arrivals = np.concatenate([arrivals, more])
    arrivals = arrivals[:needed]
    return arrivals, queue.service.sample(needed, working), first


def measure(result: Result, first: int, customers: int) -> Measures:
    """The averages over `customers` customers, from `first` on, and over the time that the simulation counted."""
    waits = result.waits[first : first + customers]
    return Measures(
        mean(waits),
        mean(result.sojourns[first : first + customers]),
        result.queue_length,
        result.number_inside,
        result.utilisation,
        mean([float(wait > 0) for wait in waits]),
    )


def replication(
    queue: Queue, warm_up: float, customers: int, seed: int | np.random.SeedSequence
) -> tuple[Result, Measures]:
    """One run. The customers that count are the first `customers` after the warm-up, and the time that counts is the one in which
    that many come on average. Both were fixed before the run, so neither average is a ratio of two random numbers."""
    arrivals, work, first = draw(queue, warm_up, customers, seed)
    result = simulate(
        queue.servers,
        arrivals.tolist(),
        work.tolist(),
        warm_up,
        warm_up + customers / queue.arrival_rate,
    )
    return result, measure(result, first, customers)


def replications(
    queue: Queue, runs: int, customers: int, seed: int, warm_up: float | None = None
) -> np.ndarray:
    """One row per independent run, and one column per measure."""
    if queue.load >= 1:
        raise ValueError(
            f"with a load of {queue.load:g} the line grows for ever, and there is no average to find; "
            "see the command empty"
        )
    if runs < 2 or customers < 1:
        raise ValueError("an interval needs 2 or more runs of 1 or more customers")
    warm = queue.warm_up if warm_up is None else warm_up
    if queue.arrival_rate * warm + customers > MOST_CUSTOMERS:
        raise ValueError(
            f"with a load of {queue.load:g} the warm-up has {queue.arrival_rate * warm:,.0f} customers; "
            f"a run has {MOST_CUSTOMERS:,} at most"
        )
    seeds = np.random.SeedSequence(seed).spawn(runs)
    return np.array([replication(queue, warm, customers, one)[1] for one in seeds])


@dataclass(frozen=True)
class Estimate:
    """A simulated average beside the true one."""

    name: str
    exact: float
    simulated: float
    error: float  # the standard error, from the runs themselves
    runs: int

    def half(self, level: float) -> float:
        return t_value(level, self.runs - 1) * self.error

    def holds(self, level: float) -> bool:
        """Whether the interval of this level holds the true value."""
        return abs(self.simulated - self.exact) <= self.half(level)

    @property
    def agrees(self) -> bool:
        """The question of a test: an interval so wide that a right program misses it once in a million times."""
        return self.holds(1 - FAILURE)


def estimates(exact: Measures, rows: np.ndarray) -> tuple[Estimate, ...]:
    centres, errors = centre_and_half(rows.T)
    return tuple(
        Estimate(name, truth, float(centre), float(error), len(rows))
        for name, truth, centre, error in zip(
            Measures._fields, exact, centres, errors, strict=True
        )
    )


@cache
def compare(queue: Queue, runs: int, customers: int, seed: int) -> tuple[Estimate, ...]:
    """The same question always has the same answer, so it is asked once."""
    return estimates(queue.theory, replications(queue, runs, customers, seed))


def inside_at(queue: Queue, times: list[float], runs: int, seed: int) -> np.ndarray:
    """How many customers there are inside at each instant, in each run, when the queue opens empty at 0."""
    found = np.empty((runs, len(times)))
    for row, child in zip(found, np.random.SeedSequence(seed).spawn(runs), strict=True):
        customers = math.ceil(queue.arrival_rate * times[-1])
        arrivals, work, _ = draw(queue, 0.0, customers, child)
        result = simulate(queue.servers, arrivals.tolist(), work.tolist())
        left = np.sort(result.simulation.finished)
        came = np.searchsorted(arrivals, times, side="right")
        row[:] = came - np.searchsorted(left, times, side="right")
    return found
