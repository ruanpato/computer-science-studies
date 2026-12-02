"""Absorbing chains: a trip that ends, where it ends and how long it takes."""

from dataclasses import dataclass

import numpy as np

from markov.chain import Chain, reachable


@dataclass(frozen=True)
class Absorption:
    transient: list[int]  # the states that the chain leaves for good some day
    absorbing: list[int]  # the states that it never leaves
    visits: np.ndarray  # the fundamental matrix N: expected visits to column j from row i, the start included
    steps: np.ndarray  # expected steps before the end, from each transient state
    variance: np.ndarray  # the variance of those steps
    ends: (
        np.ndarray
    )  # the probability of ending in each absorbing state, from each transient one


def absorption(chain: Chain) -> Absorption:
    """Cut P into Q, from transient to transient states, and R, from transient to absorbing ones.

    The expected visits are N = I + Q + Q^2 + ... = (I - Q)^-1. Adding a row gives the expected steps, N 1, and
    N R gives the probability of each end.
    """
    p = chain.transition
    absorbing = np.flatnonzero(np.diag(p) == 1).tolist()
    transient = [i for i in range(len(p)) if i not in absorbing]
    if not absorbing or not transient:
        raise ValueError(
            "the chain needs at least one state that it never leaves and one that it does"
        )
    stuck = ~reachable(p)[np.ix_(transient, absorbing)].any(axis=1)
    if stuck.any():
        names = ", ".join(
            chain.states[i] for i, bad in zip(transient, stuck, strict=True) if bad
        )
        raise ValueError(f"the chain never ends from {names}")
    identity = np.eye(len(transient))
    visits = np.linalg.inv(identity - p[np.ix_(transient, transient)])
    steps = visits.sum(axis=1)
    variance = (2 * visits - identity) @ steps - steps**2
    ends = visits @ p[np.ix_(transient, absorbing)]
    return Absorption(transient, absorbing, visits, steps, variance, ends)


def simulate(
    chain: Chain, start: int, trips: int, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """The last state and the number of steps of each trip. All the trips walk together, one step at a time."""
    absorption(chain)  # refuses a chain whose trips would never end
    ends = np.cumsum(chain.transition, axis=1)
    ends /= ends[:, -1:]
    states = np.full(trips, start)
    steps = np.zeros(trips, dtype=int)
    going = np.flatnonzero(chain.transition[states, states] < 1)
    while len(going):
        draws = rng.random(len(going))
        states[going] = (ends[states[going]] <= draws[:, None]).sum(axis=1)
        steps[going] += 1
        now = states[going]
        going = going[chain.transition[now, now] < 1]
    return states, steps
