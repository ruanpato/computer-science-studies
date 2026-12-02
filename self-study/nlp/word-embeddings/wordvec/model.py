"""The objective of negative sampling and its gradients.

A training example has the vector h of what is given, and k + 1 output vectors u: the one of the word to predict, first,
and those of k negative words. Its loss is

    -ln s(u_0 . h) - sum over i = 1..k of ln s(-u_i . h),        s(x) = 1 / (1 + exp(-x)),

that is, k + 1 logistic regressions with the label 1 for the first and 0 for the others. In skip-gram h is the input
vector of the centre word and the word to predict is one of its neighbours; in CBOW h is the mean of the input vectors
of the neighbours and the word to predict is the centre.
"""

import numpy as np


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-x))


def losses(h: np.ndarray, u: np.ndarray) -> np.ndarray:
    """The loss of each example: h has shape (examples, d) and u (examples, k + 1, d)."""
    scores = np.matmul(u, h[:, :, np.newaxis])[:, :, 0]
    return np.logaddexp(0, -scores[:, 0]) + np.logaddexp(0, scores[:, 1:]).sum(axis=1)


def gradients(h: np.ndarray, u: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The gradients of the loss of each example with respect to h and to each u.

    With the error e_i = s(u_i . h) - label_i, they are the sum of e_i u_i, and e_i h.
    """
    scores = np.matmul(u, h[:, :, np.newaxis])[:, :, 0]
    errors = sigmoid(scores)
    errors[:, 0] -= 1
    by_h = np.matmul(errors[:, np.newaxis, :], u)[:, 0]
    by_u = errors[:, :, np.newaxis] * h[:, np.newaxis, :]
    return by_h, by_u


def descend(
    matrix: np.ndarray, rows: np.ndarray, gradient: np.ndarray, rate: float
) -> None:
    """Subtracts `rate` times the gradient of each example from the row of `matrix` that it belongs to, in place. A row
    that appears several times receives the sum, which `matrix[rows] -= ...` would not do."""
    order = np.argsort(rows, kind="stable")
    ordered = rows[order]
    first = np.r_[True, ordered[1:] != ordered[:-1]]
    starts = np.flatnonzero(first)
    times = np.diff(np.r_[starts, len(rows)])
    # Most rows appear once. Only the gradients of the others are sorted and added up, which is the slow part.
    once = order[starts[times == 1]]
    matrix[rows[once]] -= rate * gradient[once]
    several = np.repeat(times > 1, times)
    if several.any():
        starts = np.flatnonzero(first[several])
        added = np.add.reduceat(gradient[order[several]], starts, axis=0)
        matrix[ordered[several][starts]] -= rate * added
