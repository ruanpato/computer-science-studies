"""The stationary distribution: the shares pi of the states that one more step does not change, pi = pi P."""

from dataclasses import dataclass

import numpy as np

from markov.chain import classes


def by_linear_solve(transition: np.ndarray) -> np.ndarray:
    """pi from the equations pi (I - P) = 0 and sum(pi) = 1.

    The equations of pi = pi P add up to 0 = 0, so one of them says nothing new; the last one gives its place to
    the sum. With one closed class the system has one solution, and the states outside the class get 0.
    """
    closed = [members for members, is_closed in classes(transition) if is_closed]
    if len(closed) > 1:
        raise ValueError(
            f"the chain has {len(closed)} closed classes, so where it ends depends on where it starts "
            "and there is no single stationary distribution"
        )
    n = len(transition)
    system = (np.eye(n) - transition).T
    system[-1] = 1.0
    right = np.zeros(n)
    right[-1] = 1.0
    solution = np.linalg.solve(system, right)
    # Rounding can leave -1e-18 in a state that is never visited in the long run.
    solution = np.maximum(solution, 0.0)
    return solution / solution.sum()


def total_variation(p: np.ndarray, q: np.ndarray) -> float:
    """Half the sum of the differences: the largest difference between the probabilities of any event."""
    return float(np.abs(p - q).sum() / 2)


@dataclass(frozen=True)
class PowerIteration:
    distribution: np.ndarray
    changes: list[float]  # the total variation between each step and the one before
    converged: bool


def by_power_iteration(
    transition: np.ndarray,
    start: np.ndarray,
    tolerance: float = 1e-12,
    limit: int = 10_000,
    lazy: bool = False,
) -> PowerIteration:
    """Multiply by P until nothing changes: start P, start P^2, start P^3...

    A periodic chain goes round forever. With lazy=True the chain tosses a coin before each step and stays
    where it is on heads, (I + P) / 2. That chain has the same stationary distribution and no period.
    """
    current = np.array(start, dtype=float)
    changes: list[float] = []
    for _ in range(limit):
        following = current @ transition
        if lazy:
            following = (current + following) / 2
        changes.append(total_variation(current, following))
        current = following
        if changes[-1] <= tolerance:
            return PowerIteration(current, changes, True)
    return PowerIteration(current, changes, False)


def second_modulus(transition: np.ndarray) -> float:
    """The second largest modulus of an eigenvalue of P: the distance to pi shrinks by about this factor a step."""
    moduli = np.sort(np.abs(np.linalg.eigvals(transition)))[::-1]
    return float(moduli[1]) if len(moduli) > 1 else 0.0


def balance_gap(transition: np.ndarray, pi: np.ndarray) -> float:
    """The largest |pi_i P_ij - pi_j P_ji|. It is 0 when the chain satisfies detailed balance: as much flows from
    i to j as from j to i, and a film of the chain looks the same played backwards."""
    flow = pi[:, None] * transition
    return float(np.abs(flow - flow.T).max())


def frequencies(path: np.ndarray, states: int) -> np.ndarray:
    """The share of the steps spent in each state. The start is not a step: nobody drew it."""
    return np.bincount(path[1:], minlength=states) / (len(path) - 1)


def frequency_errors(
    transition: np.ndarray, pi: np.ndarray, steps: int, values: np.ndarray | None = None
) -> np.ndarray:
    """The standard error of the frequency of each state in a trajectory of so many steps.

    Consecutive steps are not independent, so sqrt(pi (1 - pi) / n) is wrong. The covariances of all the pairs of
    steps add up to a closed form with Z = (I - P + 1 pi)^-1: for the average of f over a long trajectory, with
    g = f - pi f, the variance times n tends to 2 pi (g * Z g) - pi g^2. The frequency of a state is the average of
    the f that is 1 there and 0 elsewhere. `values` gives other functions f, one per column.
    """
    n = len(transition)
    functions = np.eye(n) if values is None else np.asarray(values, dtype=float)
    centred = functions - pi @ functions
    z = np.linalg.inv(np.eye(n) - transition + np.outer(np.ones(n), pi))
    variance = 2 * pi @ (centred * (z @ centred)) - pi @ centred**2
    return np.sqrt(np.maximum(variance, 0.0) / steps)
