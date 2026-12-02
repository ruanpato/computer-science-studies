"""The samplers on a handful of states, where every probability can be written down.

A sampler on a finite set is a transition matrix. The work on Markov chains finds its stationary distribution, and
it has to be the target.
"""

import numpy as np

from markov.chain import Chain


def metropolis_matrix(target: np.ndarray, proposal: np.ndarray) -> np.ndarray:
    """P[x, y] = q(x, y) min(1, p(y) q(y, x) / (p(x) q(x, y))) for y other than x; what is rejected stays in x."""
    flow = target[:, None] * proposal
    with np.errstate(divide="ignore", invalid="ignore"):
        accept = np.where(flow > 0, np.minimum(1, flow.T / flow), 0.0)
    moves = proposal * accept
    np.fill_diagonal(moves, 0.0)
    return moves + np.diag(1 - moves.sum(axis=1))


def gibbs_matrix(joint: np.ndarray, axis: int) -> np.ndarray:
    """One Gibbs update of one variable of a joint table, as a matrix over all the cells in the order of ravel."""
    cells = list(np.ndindex(joint.shape))
    moves = np.zeros((len(cells), len(cells)))
    share = joint / joint.sum(axis=axis, keepdims=True)
    for i, before in enumerate(cells):
        for j, after in enumerate(cells):
            same = all(before[k] == after[k] for k in range(joint.ndim) if k != axis)
            if same:
                moves[i, j] = share[after]
    return moves


def snacks() -> tuple[Chain, np.ndarray]:
    """The example of the concept note: three snacks with weights 1, 2 and 3, and a proposal that picks one of the
    other two. The weights add up to 6, and the sampler never needs to know it."""
    weights = np.array([1.0, 2.0, 3.0])
    proposal = (1 - np.eye(3)) / 2
    moves = metropolis_matrix(weights, proposal)
    return Chain(("tuna", "cheese", "pastel"), moves), weights / weights.sum()


def cat_table() -> np.ndarray:
    """P(rain, window, wet) of a small Bayesian network, rain -> wet <- window, for Gibbs on discrete variables: it
    rains 3 days in 10, the window is open half of the time, and the cat gets wet as the last table says."""
    rain = np.array([0.7, 0.3])
    window = np.array([0.5, 0.5])
    wet = np.array([[0.02, 0.05], [0.10, 0.80]])  # wet[rain, window]
    return np.stack([1 - wet, wet], axis=-1) * rain[:, None, None] * window[:, None]
