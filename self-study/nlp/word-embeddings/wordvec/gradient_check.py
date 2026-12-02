"""The gradients of wordvec.model against finite differences, on a vocabulary of seven words."""

from dataclasses import dataclass

import numpy as np

from wordvec.model import losses
from wordvec.training import Training, context_mean, step

STEP = 1e-5


@dataclass(frozen=True)
class Check:
    """The largest difference between the two gradients over every entry of a matrix, beside the largest entry."""

    matrix: str
    entries: int
    largest: float
    difference: float


def tiny_batch(
    model: str, seed: int = 0, words: int = 7, size: int = 4, negatives: int = 3
) -> tuple[Training, np.ndarray, np.ndarray]:
    """Random matrices and five examples. Words repeat between the examples and inside one of them, as they do in a real
    batch: there, the gradients of the same row add up."""
    rng = np.random.default_rng(seed)
    state = Training(rng.normal(size=(words, size)), rng.normal(size=(words, size)))
    targets = rng.integers(words, size=(5, negatives + 1))
    targets[0] = targets[0, 0]
    if model == "skipgram":
        given = rng.integers(words, size=5)
        given[1] = given[0]
    else:
        given = rng.integers(-1, words, size=(5, 4))
        given[:, 0] = np.maximum(given[:, 0], 0)
        given[2] = [3, 3, -1, 1]
    return state, given, targets


def batch_loss(state: Training, given: np.ndarray, targets: np.ndarray) -> float:
    if given.ndim == 1:
        h = state.input[given]
    else:
        h = context_mean(state.input, given)[0]
    return float(losses(h, state.output[targets]).sum())


def check(model: str, seed: int = 0) -> list[Check]:
    """The gradient of the loss of a batch, entry by entry: (L(x + e) - L(x - e)) / 2e beside the one that a step of
    training with rate 1 subtracts."""
    state, given, targets = tiny_batch(model, seed)
    after = Training(state.input.copy(), state.output.copy())
    step(after, given, targets, rate=1.0)
    checks = []
    for name in ("input", "output"):
        matrix = getattr(state, name)
        analytic = matrix - getattr(after, name)
        numeric = np.empty_like(matrix)
        for place in np.ndindex(matrix.shape):
            kept = matrix[place]
            matrix[place] = kept + STEP
            above = batch_loss(state, given, targets)
            matrix[place] = kept - STEP
            below = batch_loss(state, given, targets)
            matrix[place] = kept
            numeric[place] = (above - below) / (2 * STEP)
        checks.append(
            Check(
                name,
                matrix.size,
                float(np.abs(analytic).max()),
                float(np.abs(analytic - numeric).max()),
            )
        )
    return checks
