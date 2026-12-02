"""The definitions, by enumerating all N^T paths: the reference the fast algorithms are compared with."""

from itertools import product
from typing import NamedTuple

import numpy as np

LIMIT = 1_000_000


class Enumeration(NamedTuple):
    likelihood: float  # the sum over every path
    best_path: (
        np.ndarray
    )  # the path with the largest probability; the first one when there is a tie
    best_probability: float
    gamma: np.ndarray  # gamma[t, i] = P(q_t = i | o)
    xi: np.ndarray  # the expected count of each transition given o
    paths: int


def enumerate_paths(
    initial: np.ndarray,
    transition: np.ndarray,
    likelihoods: np.ndarray,
    final: np.ndarray | None = None,
) -> Enumeration:
    """Adds up and compares the joint probability of every path. Only for short sequences."""
    length, n = likelihoods.shape
    if n**length > LIMIT:
        raise ValueError(f"{n}^{length} paths are too many to enumerate")
    total, best, best_probability = 0.0, None, -1.0
    gamma, xi = np.zeros((length, n)), np.zeros((n, n))
    for path in product(range(n), repeat=length):
        probability = initial[path[0]] * likelihoods[0, path[0]]
        for t in range(1, length):
            probability *= transition[path[t - 1], path[t]] * likelihoods[t, path[t]]
        if final is not None:
            probability *= final[path[-1]]
        total += probability
        if probability > best_probability:
            best, best_probability = path, probability
        for t, state in enumerate(path):
            gamma[t, state] += probability
            if t > 0:
                xi[path[t - 1], state] += probability
    if total > 0:
        gamma /= total
        xi /= total
    return Enumeration(
        float(total), np.array(best), float(best_probability), gamma, xi, n**length
    )
