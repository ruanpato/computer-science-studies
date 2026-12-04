"""What queueing theory says about a queue in its steady state, and about how long one has to look at it.

The customers arrive as a Poisson process of rate lam. Each of the c servers works at rate mu, so the offered load a = lam / mu is
the mean number of busy servers, and the load of each one is rho = a / c. With rho of 1 or more there is no steady state: the line
grows for ever, and the averages here are infinite.
"""

import math
from collections.abc import Sequence
from typing import NamedTuple

import numpy as np


class Measures(NamedTuple):
    """The averages that the simulation estimates too."""

    waiting: float  # Wq: in the line, before the service
    sojourn: float  # W: from the arrival to the departure
    queue_length: float  # Lq: customers in the line
    number_inside: float  # L: customers in the line or in service
    utilisation: float  # share of the time of the servers spent working
    wait_probability: float  # share of the customers who wait at all


NAMES = {
    "waiting": "waiting time Wq",
    "sojourn": "time inside W",
    "queue_length": "in the line Lq",
    "number_inside": "inside L",
    "utilisation": "utilisation",
    "wait_probability": "P(wait > 0)",
}


def check_rates(arrival_rate: float, service_rate: float, servers: int) -> None:
    for name, rate in (("arrival", arrival_rate), ("service", service_rate)):
        if not (rate > 0 and math.isfinite(rate)):
            raise ValueError(f"the {name} rate must be above 0, not {rate:g}")
    if servers < 1:
        raise ValueError(f"a queue needs 1 or more servers, not {servers}")


def erlang_b(servers: int, offered: float) -> float:
    """The share of the customers who find every server busy when there is no line and they go away.

    The formula is (a^c / c!) / (sum of a^k / k! for k from 0 to c), and its powers overflow with a few hundred servers. The
    recurrence B(0) = 1, B(k) = a B(k - 1) / (k + a B(k - 1)) never leaves the interval from 0 to 1, and only adds and
    multiplies positive numbers.
    """
    blocked = 1.0
    for k in range(1, servers + 1):
        blocked = offered * blocked / (k + offered * blocked)
    return blocked


def erlang_c(servers: int, offered: float) -> float:
    """The probability that a customer has to wait in an M/M/c queue: B / (1 - rho (1 - B))."""
    load = offered / servers
    if load >= 1:
        return 1.0
    blocked = erlang_b(servers, offered)
    return blocked / (1 - load * (1 - blocked))


def from_waiting(
    waiting: float, arrival_rate: float, service: float, load: float, chance: float
) -> Measures:
    """Little's law, L = lam W, applied to the line and to the whole system, gives the lengths from one waiting time."""
    sojourn = waiting + service
    return Measures(
        waiting,
        sojourn,
        arrival_rate * waiting,
        arrival_rate * sojourn,
        load,
        chance,
    )


NEVER_SETTLES = Measures(math.inf, math.inf, math.inf, math.inf, 1.0, 1.0)


def mmc(arrival_rate: float, service_rate: float, servers: int = 1) -> Measures:
    """M/M/c. Who waits sees every server busy, and they free themselves at the rate c mu while the customers come at lam, which
    makes the wait exponential with rate c mu - lam."""
    check_rates(arrival_rate, service_rate, servers)
    offered = arrival_rate / service_rate
    if offered >= servers:
        return NEVER_SETTLES
    chance = erlang_c(servers, offered)
    waiting = chance / (servers * service_rate - arrival_rate)
    return from_waiting(
        waiting, arrival_rate, 1 / service_rate, offered / servers, chance
    )


def mg1(arrival_rate: float, service: float, second_moment: float) -> Measures:
    """M/G/1, any service times with this mean E[S] and this E[S^2]: the Pollaczek-Khinchine formula."""
    check_rates(arrival_rate, 1 / service, 1)
    load = arrival_rate * service
    if load >= 1:
        return NEVER_SETTLES
    waiting = arrival_rate * second_moment / (2 * (1 - load))
    return from_waiting(waiting, arrival_rate, service, load, load)


def waits_longer(
    time: float, arrival_rate: float, service_rate: float, servers: int = 1
) -> float:
    """P(wait > t) = C e^(-(c mu - lam) t) in an M/M/c queue."""
    chance = mmc(arrival_rate, service_rate, servers).wait_probability
    return chance * math.exp(
        -max(0.0, servers * service_rate - arrival_rate) * max(0.0, time)
    )


def states(
    arrival_rate: float, service_rate: float, servers: int, upto: int
) -> np.ndarray:
    """The share of the time with 0, 1, ..., `upto` customers inside an M/M/c queue.

    The probability of having to wait is the one of c or more inside, p(c) / (1 - rho). From p(c), each state has a factor rho to
    the right and k / a to the left. Nothing overflows on that way.
    """
    one = mmc(arrival_rate, service_rate, servers)
    if not math.isfinite(one.number_inside):
        raise ValueError("a queue with a load of 1 or more has no steady state")
    offered, load = arrival_rate / service_rate, one.utilisation
    p = np.zeros(max(upto, servers) + 1)
    p[servers] = one.wait_probability * (1 - load)
    for k in range(servers, 0, -1):
        p[k - 1] = p[k] * k / offered
    for k in range(servers, upto):
        p[k + 1] = p[k] * load
    return p[: upto + 1]


def enough_states(arrival_rate: float, service_rate: float, servers: int) -> int:
    """So many that the rest of them have a probability below 1e-40."""
    load = arrival_rate / service_rate / servers
    if load >= 1:
        raise ValueError("a queue with a load of 1 or more has no steady state")
    return servers + math.ceil(-40 * math.log(10) / math.log(load)) + 1


def time_average_variance(
    values: Sequence[float] | np.ndarray, p: np.ndarray, arrival_rate: float
) -> float:
    """How slowly a time average settles: the v with variance(average over a long time T) close to v / T.

    `values[n]` is the number that is averaged, while there are n inside, and p the steady state. For a chain that only moves to
    its neighbours,

        v = 2 sum_j (sum_(i <= j) (values[i] - average) p[i])^2 / (lam p[j]).

    The inner sum is taken from the side with the fewer customers to lose digits with.
    """
    values = np.asarray(values, dtype=float)
    excess = (values - values @ p) * p
    left = np.cumsum(excess)
    right = -np.append(np.cumsum(excess[:0:-1])[::-1], 0.0)
    flow = np.where(np.cumsum(p) < 0.5, left, right)
    inside = p > 0
    return float(2 * (flow[inside] ** 2 / (arrival_rate * p[inside])).sum())


def settling(arrival_rate: float, service_rate: float, servers: int = 1) -> Measures:
    """That v for the three time averages of an M/M/c queue. The averages over customers have none here, and are nan."""
    top = enough_states(arrival_rate, service_rate, servers)
    p = states(arrival_rate, service_rate, servers, top)
    n = np.arange(top + 1)

    def slow(values: np.ndarray) -> float:
        return time_average_variance(values, p, arrival_rate)

    return Measures(
        math.nan,
        math.nan,
        slow(np.maximum(0, n - servers)),
        slow(n),
        slow(np.minimum(n, servers) / servers),
        math.nan,
    )


def waits_variance(load: float) -> float:
    """The variance of one wait in an M/M/1 queue in its steady state, in squared service times."""
    return load * (2 - load) / (1 - load) ** 2


def waits_settling(load: float) -> float:
    """For the average of n consecutive waits of an M/M/1 queue, in squared service times: the v with variance close to v / n.

    If the waits were independent it would be the variance of one of them. It is many times that, because who waits long has
    neighbours who wait long.
    """
    return load * (2 + 5 * load - 4 * load**2 + load**3) / (1 - load) ** 4


def needed_customers(load: float, precision: float, z: float, servers: int = 1) -> int:
    """How many customers have to pass for the interval of the mean number inside to be within `precision` of it, such as 0.05."""
    arrival_rate = load * servers
    one = mmc(arrival_rate, 1.0, servers)
    v = settling(arrival_rate, 1.0, servers).number_inside
    time = v * (z / (precision * one.number_inside)) ** 2
    return math.ceil(arrival_rate * time)
