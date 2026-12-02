"""k-means: Lloyd's two steps, the k-means++ choice of the first centres, and restarts."""

from dataclasses import dataclass, field

import numpy as np


def assign(X: np.ndarray, centres: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The closest centre of each sample, the first one when there is a tie, and the squared distance to it."""
    squares = np.stack([np.sum((X - c) ** 2, axis=1) for c in centres], axis=1)
    labels = np.argmin(squares, axis=1)
    return labels, squares[np.arange(len(X)), labels]


def plus_plus(
    X: np.ndarray, k: int, rng: np.random.Generator, trials: int = 1
) -> np.ndarray:
    """The k-means++ centres: k samples, the first at random and each next one with a chance proportional to its
    squared distance to the closest centre so far. With more trials, each step draws that many samples and
    keeps the one that lowers the inertia the most."""
    chosen = [int(rng.integers(len(X)))]
    squares = np.sum((X - X[chosen[0]]) ** 2, axis=1)
    while len(chosen) < k:
        total = squares.sum()
        chances = squares / total if total > 0 else None
        drawn = rng.choice(len(X), size=trials, p=chances)
        options = [np.minimum(squares, np.sum((X - X[i]) ** 2, axis=1)) for i in drawn]
        best = int(np.argmin([option.sum() for option in options]))
        chosen.append(int(drawn[best]))
        squares = options[best]
    return X[chosen].copy()


def random_centres(X: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
    """k different samples, all with the same chance."""
    return X[rng.choice(len(X), size=k, replace=False)].copy()


STARTS = {"k-means++": plus_plus, "random": random_centres}


@dataclass(frozen=True)
class Run:
    """One descent. `history[i]` is the inertia of the i-th assignment, and `path[i]` the centres it used."""

    centres: np.ndarray
    labels: np.ndarray
    history: list[float]
    path: list[np.ndarray]
    converged: bool

    @property
    def inertia(self) -> float:
        return self.history[-1]


def lloyd(X: np.ndarray, centres: np.ndarray, max_iterations: int = 300) -> Run:
    """Repeat: each sample goes to its closest centre, and each centre to the mean of its samples, until no sample
    changes. Neither step can raise the inertia, the sum of the squared distances to the centres.

    A centre that lost all its samples moves to the sample that is farthest from its own centre, which lowers the
    inertia too.
    """
    X, centres = np.asarray(X, dtype=float), np.array(centres, dtype=float)
    labels, squares = assign(X, centres)
    history, path = [float(squares.sum())], [centres]
    for _ in range(max_iterations):
        sizes = np.bincount(labels, minlength=len(centres))
        moved = np.zeros_like(centres)
        np.add.at(moved, labels, X)
        moved = moved / np.maximum(sizes, 1)[:, np.newaxis]
        empty = np.flatnonzero(sizes == 0)
        moved[empty] = X[np.argsort(-squares, kind="stable")[: len(empty)]]
        centres = moved
        before = labels
        labels, squares = assign(X, centres)
        history.append(float(squares.sum()))
        path.append(centres)
        if np.array_equal(labels, before) and not len(empty):
            return Run(centres, labels, history, path, True)
    return Run(centres, labels, history, path, False)


@dataclass
class KMeans:
    """The best of `restarts` descents, by the inertia. Features in different units should be standardised first,
    since the inertia adds their squares."""

    k: int = 3
    start: str = "k-means++"
    restarts: int = 10
    max_iterations: int = 300
    seed: int = 0

    best_: Run = field(init=False, repr=False)
    runs_: list[Run] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.k < 1 or self.restarts < 1:
            raise ValueError(
                f"k and restarts must be at least 1, not {self.k} and {self.restarts}"
            )
        if self.start not in STARTS:
            raise ValueError(
                f"the start must be one of {', '.join(STARTS)}, not {self.start!r}"
            )

    def fit(self, X: np.ndarray, y=None) -> "KMeans":
        X = np.asarray(X, dtype=float)
        if len(X) < self.k:
            raise ValueError(f"{self.k} groups cannot be made of {len(X)} samples")
        rng = np.random.default_rng(self.seed)
        self.runs_ = [
            lloyd(X, STARTS[self.start](X, self.k, rng), self.max_iterations)
            for _ in range(self.restarts)
        ]
        self.best_ = min(self.runs_, key=lambda run: run.inertia)
        return self

    @property
    def centres_(self) -> np.ndarray:
        return self.best_.centres

    @property
    def labels_(self) -> np.ndarray:
        return self.best_.labels

    @property
    def inertia_(self) -> float:
        return self.best_.inertia

    def predict(self, X: np.ndarray) -> np.ndarray:
        return assign(np.asarray(X, dtype=float), self.centres_)[0]
