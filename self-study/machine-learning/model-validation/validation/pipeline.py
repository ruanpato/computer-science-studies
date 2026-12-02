"""A chain of steps fitted together, so that cross-validation fits all of them on the training part alone.

A step has fit(X, y) and transform(X); the last one is the model, with fit(X, y) and predict(X).
"""

from dataclasses import dataclass, field

import numpy as np

from validation import neighbours  # noqa: F401  (puts classifiers on the path)

from classifiers.data import Standardiser  # isort: skip


class Standardise:
    """z = (x - mean) / sd of each feature, learned in fit: the Standardiser of the classifiers work."""

    def fit(self, X: np.ndarray, y=None) -> "Standardise":
        self.scaler_ = Standardiser().fit(np.asarray(X, dtype=float))
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return self.scaler_.transform(np.asarray(X, dtype=float))


def correlations(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The correlation of each feature with y; 0 for a constant feature."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    Xc, yc = X - X.mean(axis=0), y - y.mean()
    scale = np.sqrt(np.sum(Xc * Xc, axis=0) * (yc @ yc))
    return np.divide(Xc.T @ yc, scale, out=np.zeros(X.shape[1]), where=scale > 0)


@dataclass
class SelectBest:
    """Keeps the k features most correlated with y, in absolute value, as seen in fit.

    For two classes coded 0 and 1 and for a regression this is the order of the F statistic, since
    F = (n - 2) r^2 / (1 - r^2) rises with |r|.
    """

    k: int
    kept_: np.ndarray = field(init=False, repr=False)

    def fit(self, X: np.ndarray, y: np.ndarray) -> "SelectBest":
        d = X.shape[1]
        if not 1 <= self.k <= d:
            raise ValueError(f"k must be from 1 to {d}, not {self.k}")
        strength = np.abs(correlations(X, y))
        self.kept_ = np.sort(np.argsort(-strength, kind="stable")[: self.k])
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        return X[:, self.kept_]


class Pipeline:
    """Pipeline(step, ..., model): fit learns each step on the output of the one before, then the model."""

    def __init__(self, *steps) -> None:
        if not steps:
            raise ValueError("a pipeline needs at least a model")
        self.steps = steps[:-1]
        self.model = steps[-1]

    def fit(self, X: np.ndarray, y: np.ndarray) -> "Pipeline":
        for step in self.steps:
            X = step.fit(X, y).transform(X)
        self.model.fit(X, y)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        """What the model receives: X through every step but the last."""
        for step in self.steps:
            X = step.transform(X)
        return X

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(self.transform(X))

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict_proba(self.transform(X))
