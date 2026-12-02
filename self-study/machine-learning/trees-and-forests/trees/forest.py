"""A random forest: many deep trees, each on a bootstrap sample and with few features to choose from at each
node, whose probabilities are averaged."""

from collections.abc import Iterator
from dataclasses import dataclass, field

import numpy as np

from trees.tree import DecisionTree


@dataclass
class RandomForest:
    """`max_features` is "sqrt" for the integer part of the square root of the number of features, a number,
    or None for all of them, and then the forest is plain bagging.

    Each tree has a generator of its own, derived from the seed and from its position, so that a forest of 200
    trees begins with the 100 trees of the smaller one.
    """

    n_trees: int = 100
    criterion: str = "gini"
    max_features: str | int | None = "sqrt"
    max_depth: int | None = None
    min_samples_leaf: int = 1
    bootstrap: bool = True
    seed: int = 0

    classes_: np.ndarray = field(init=False, repr=False)
    trees_: list[DecisionTree] = field(init=False, repr=False)
    out_of_bag_: np.ndarray = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.n_trees < 1:
            raise ValueError(f"a forest needs at least 1 tree, not {self.n_trees}")
        if isinstance(self.max_features, str) and self.max_features != "sqrt":
            raise ValueError(
                f"max_features must be sqrt, a number or None, not {self.max_features!r}"
            )

    def fit(self, X: np.ndarray, y: np.ndarray) -> "RandomForest":
        X = np.asarray(X, dtype=float)
        n, d = X.shape
        self.classes_, codes = np.unique(y, return_inverse=True)
        onehot = np.eye(len(self.classes_))[codes]
        m = int(np.sqrt(d)) if self.max_features == "sqrt" else self.max_features
        self.trees_ = []
        self.out_of_bag_ = np.zeros((self.n_trees, n), dtype=bool)
        sequences = np.random.SeedSequence(self.seed).spawn(self.n_trees)
        for t, sequence in enumerate(sequences):
            rng = np.random.default_rng(sequence)
            drawn = rng.integers(0, n, n) if self.bootstrap else np.arange(n)
            self.out_of_bag_[t] = np.bincount(drawn, minlength=n) == 0
            tree = DecisionTree(
                self.criterion,
                self.max_depth,
                min_samples_leaf=self.min_samples_leaf,
                max_features=m,
            )
            self.trees_.append(tree.grow(X[drawn], onehot[drawn], self.classes_, rng))
        self.X_, self.codes_ = X, codes
        return self

    def staged_proba(self, X: np.ndarray) -> Iterator[np.ndarray]:
        """The probabilities of the first 1, 2, 3, ... trees."""
        total = np.zeros((len(X), len(self.classes_)))
        for t, tree in enumerate(self.trees_, start=1):
            total += tree.predict_proba(X)
            yield total / t

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """The mean of the probabilities of the trees."""
        return sum(tree.predict_proba(X) for tree in self.trees_) / len(self.trees_)

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]

    def staged_oob(self) -> Iterator[np.ndarray]:
        """The out-of-bag probabilities of the training samples after 1, 2, 3, ... trees: for each sample, the
        mean over the trees whose bootstrap sample missed it. A row is NaN while no tree has missed it."""
        if not self.bootstrap:
            raise ValueError(
                "without the bootstrap, no tree has samples out of its bag"
            )
        total = np.zeros((len(self.X_), len(self.classes_)))
        seen = np.zeros((len(self.X_), 1))
        for tree, out in zip(self.trees_, self.out_of_bag_, strict=True):
            total[out] += tree.predict_proba(self.X_[out])
            seen[out] += 1
            yield np.divide(
                total, seen, out=np.full_like(total, np.nan), where=seen > 0
            )

    def staged_oob_error(self) -> np.ndarray:
        """The share of mistakes of the out-of-bag votes after 1, 2, 3, ... trees, over the samples voted on."""
        errors = []
        for proba in self.staged_oob():
            voted = ~np.isnan(proba[:, 0])
            wrong = np.argmax(proba[voted], axis=1) != self.codes_[voted]
            errors.append(wrong.mean() if len(wrong) else np.nan)
        return np.array(errors)

    @property
    def oob_error_(self) -> float:
        return float(self.staged_oob_error()[-1])

    @property
    def feature_importances_(self) -> np.ndarray:
        """The mean of the importances by impurity of the trees, divided by its total."""
        grown = [tree for tree in self.trees_ if tree.n_nodes > 1]
        if not grown:
            return np.zeros(self.trees_[0].n_features_)
        mean = np.mean([tree.feature_importances_ for tree in grown], axis=0)
        return mean / mean.sum()
