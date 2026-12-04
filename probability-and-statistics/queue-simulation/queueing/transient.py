"""The exact mean of an M/M/c queue that opens empty, at any instant, also when it has no steady state.

The number of customers inside is a Markov chain in continuous time. Uniformisation turns it into a chain in steps: let a clock
tick as a Poisson process of rate lam + c mu, fast enough for every state, and at each tick move one up, one down or not at all.
The state at time t is then the state after a Poisson number of ticks.
"""

import math
from collections.abc import Callable, Sequence

import numpy as np

from queueing.theory import check_rates, enough_states


def largest_state(
    arrival_rate: float, service_rate: float, servers: int, time: float
) -> int:
    """A number of customers that the queue does not reach, up to a probability far below any rounding."""
    came = arrival_rate * time
    many = math.ceil(came + 12 * math.sqrt(came) + 40)
    if arrival_rate >= servers * service_rate:
        return many
    # A queue that starts empty is never fuller, in probability, than in the steady state.
    return min(many, enough_states(arrival_rate, service_rate, servers))


def advance(
    p: np.ndarray, up: float, down: np.ndarray, rate: float, time: float
) -> np.ndarray:
    """The probabilities `time` later: the sum over k of P(k ticks) times the probabilities after k ticks."""
    mean = rate * time
    last = math.ceil(mean + 10 * math.sqrt(mean) + 30)
    result = np.zeros_like(p)
    for k in range(last + 1):
        weight = math.exp(k * math.log(mean) - mean - math.lgamma(k + 1))
        if weight > 1e-20:
            result += weight * p
        moved = p * (1 - up - down)
        moved[1:] += up * p[:-1]
        moved[-1] += up * p[-1]  # nobody enters above the largest state
        moved[:-1] += down[1:] * p[1:]
        p = moved
    return result


def means(
    arrival_rate: float,
    service_rate: float,
    servers: int,
    times: Sequence[float],
    values: Callable[[np.ndarray], np.ndarray] = lambda n: n,
) -> np.ndarray:
    """The mean of values(number inside) at each of the increasing times, for a queue that is empty at 0."""
    check_rates(arrival_rate, service_rate, servers)
    if not times or times[0] <= 0 or list(times) != sorted(set(times)):
        raise ValueError("the instants must be above 0 and in increasing order")
    top = largest_state(arrival_rate, service_rate, servers, times[-1])
    n = np.arange(top + 1)
    rate = arrival_rate + servers * service_rate
    down = np.minimum(n, servers) * service_rate / rate
    p = np.zeros(top + 1)
    p[0] = 1.0
    found, before = [], 0.0
    for time in times:
        p = advance(p, arrival_rate / rate, down, rate, time - before)
        before = time
        found.append(float(values(n) @ p))
    return np.array(found)
