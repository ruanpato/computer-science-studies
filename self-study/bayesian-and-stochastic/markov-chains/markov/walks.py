"""Random walks on a grid: one step along one axis at a time, and the question of coming back to the origin."""

import math

import numpy as np


def origin_probabilities(dimension: int, half: int) -> np.ndarray:
    """u[k], the probability of being at the origin after 2k steps, for k from 0 to `half`.

    It takes an even number of steps to come back, as many one way as the other on each axis.

    1 dimension: C(2k, k) / 4^k.
    2 dimensions: the square of that. Turn the grid by 45 degrees, and each step is one step of two
    independent walks in one dimension.
    3 dimensions: C(2k, k) / 36^k times the sum over j of C(k, j)^2 C(2j, j), where 2j steps are outside the
    first axis.
    """
    if dimension not in (1, 2, 3):
        raise ValueError(f"the grid must have 1, 2 or 3 dimensions, not {dimension}")
    if dimension < 3:
        one = np.ones(half + 1)
        for k in range(1, half + 1):
            one[k] = one[k - 1] * (2 * k - 1) / (2 * k)
        return one**dimension
    log_factorial = np.array([math.lgamma(i + 1) for i in range(2 * half + 1)])
    central = log_factorial[::2] - 2 * log_factorial[: half + 1]  # ln C(2k, k)
    values = np.ones(half + 1)
    for k in range(1, half + 1):
        j = np.arange(k + 1)
        choose = log_factorial[k] - log_factorial[j] - log_factorial[k - j]
        terms = central[k] - k * math.log(36) + 2 * choose + central[j]
        values[k] = np.exp(terms).sum()
    return values


def first_return_probabilities(at_origin: np.ndarray) -> np.ndarray:
    """f[k], the probability that the first return happens at step 2k, from the u of origin_probabilities.

    Whoever is at the origin at step 2k came back for the first time at some step 2j, and then was there again
    2(k - j) steps later: u_k = f_1 u_(k-1) + f_2 u_(k-2) + ... + f_k. So f_k is what is missing.
    """
    first = np.zeros(len(at_origin))
    for k in range(1, len(at_origin)):
        first[k] = at_origin[k] - first[1:k] @ at_origin[k - 1 : 0 : -1]
    return first


def simulate(
    dimension: int, steps: int, walks: int, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """For each walk, the step of its first return (0 when it never came back) and how many returns it had."""
    origin_probabilities(dimension, 0)  # refuses other dimensions
    places = np.zeros((walks, dimension), dtype=int)
    first = np.zeros(walks, dtype=int)
    returns = np.zeros(walks, dtype=int)
    everyone = np.arange(walks)
    for step in range(1, steps + 1):
        moves = rng.integers(2 * dimension, size=walks)
        places[everyone, moves // 2] += 2 * (moves % 2) - 1
        home = ~places.any(axis=1)
        returns += home
        first[home & (first == 0)] = step
    return first, returns


def trajectory(dimension: int, steps: int, rng: np.random.Generator) -> np.ndarray:
    """The places of one walk, from the origin."""
    moves = rng.integers(2 * dimension, size=steps)
    jumps = np.zeros((steps + 1, dimension), dtype=int)
    jumps[np.arange(1, steps + 1), moves // 2] = 2 * (moves % 2) - 1
    return jumps.cumsum(axis=0)
