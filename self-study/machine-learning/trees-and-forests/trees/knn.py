"""k-nearest neighbours: keep the training set, and let the k closest samples vote."""

from dataclasses import dataclass, field

import numpy as np

from trees.distances import METRICS, pairwise

# Distances are computed for this many (new sample, training sample, feature) triples at a time, about 64 MB.
BLOCK = 8_000_000


@dataclass
class KNearestNeighbours:
    """The class with the most votes among the k nearest training samples.

    `weights` "uniform" gives each neighbour one vote, and "distance" gives 1/d; a neighbour at distance 0
    silences those that are farther away. Two neighbours at the same distance are taken in the order of the
    training set, and a tie of votes goes to the class that comes first in `classes_`.
    """

    k: int = 5
    metric: str = "euclidean"
    p: float = 3.0
    weights: str = "uniform"
    classes_: np.ndarray = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.k < 1:
            raise ValueError(f"k must be at least 1, not {self.k}")
        if self.metric not in METRICS:
            raise ValueError(
                f"the metric must be one of {', '.join(METRICS)}, not {self.metric!r}"
            )
        if self.weights not in ("uniform", "distance"):
            raise ValueError(
                f"the weights must be uniform or distance, not {self.weights!r}"
            )

    def fit(self, X: np.ndarray, y: np.ndarray) -> "KNearestNeighbours":
        X = np.asarray(X, dtype=float)
        if self.k > len(X):
            raise ValueError(
                f"k = {self.k} neighbours cannot be found among {len(X)} training samples"
            )
        self.X_ = X
        self.classes_, self.codes_ = np.unique(y, return_inverse=True)
        return self

    def neighbours(self, X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The distances to the k nearest training samples, in increasing order, and their indices."""
        X = np.asarray(X, dtype=float)
        step = max(1, BLOCK // max(1, self.X_.size))
        distances = np.empty((len(X), self.k))
        indices = np.empty((len(X), self.k), dtype=int)
        for start in range(0, len(X), step):
            D = pairwise(X[start : start + step], self.X_, self.metric, self.p)
            nearest = np.argsort(D, axis=1, kind="stable")[:, : self.k]
            indices[start : start + step] = nearest
            distances[start : start + step] = np.take_along_axis(D, nearest, axis=1)
        return distances, indices

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """The share of the votes of each class."""
        distances, indices = self.neighbours(X)
        votes = np.ones_like(distances)
        if self.weights == "distance":
            touching = distances == 0
            votes = np.divide(1.0, distances, out=votes, where=~touching)
            some = touching.any(axis=1)
            votes[some] = touching[some]
        shares = np.zeros((len(distances), len(self.classes_)))
        np.add.at(
            shares, (np.arange(len(shares))[:, np.newaxis], self.codes_[indices]), votes
        )
        return shares / shares.sum(axis=1, keepdims=True)

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]
