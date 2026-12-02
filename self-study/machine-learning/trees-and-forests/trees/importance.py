"""The importance of a feature by permutation: shuffle its column, and see how much worse the model becomes."""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np


def accuracy(y: np.ndarray, predicted: np.ndarray) -> float:
    return float(np.mean(y == predicted))


@dataclass(frozen=True)
class Permutation:
    """`drops[j, r]` is the score lost in the r-th shuffle of the feature j."""

    score: float
    drops: np.ndarray

    @property
    def mean(self) -> np.ndarray:
        return self.drops.mean(axis=1)

    @property
    def spread(self) -> np.ndarray:
        return self.drops.std(axis=1)


def permutation_importance(
    model,
    X: np.ndarray,
    y: np.ndarray,
    repeats: int = 10,
    seed: int = 0,
    score: Callable[[np.ndarray, np.ndarray], float] = accuracy,
) -> Permutation:
    """The fitted model is not fitted again. Shuffling a column keeps its values and breaks its link with the
    labels and with the other columns, so the drop says how much the model leans on the feature. Measured on
    samples that the model has not seen, a feature that only helped it to memorise has a drop near 0."""
    if repeats < 1:
        raise ValueError(f"the number of shuffles must be at least 1, not {repeats}")
    X, y = np.array(X, dtype=float), np.asarray(y)
    rng = np.random.default_rng(seed)
    base = score(y, model.predict(X))
    drops = np.empty((X.shape[1], repeats))
    for j in range(X.shape[1]):
        column = X[:, j].copy()
        for r in range(repeats):
            X[:, j] = rng.permutation(column)
            drops[j, r] = base - score(y, model.predict(X))
        X[:, j] = column
    return Permutation(base, drops)
