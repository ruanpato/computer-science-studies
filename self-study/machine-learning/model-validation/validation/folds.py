"""Splits for cross-validation: k-fold, stratified k-fold and their repetition.

Each class has the `split` and `get_n_splits` of scikit-learn's splitters, so that either can be given to
the functions of this work or to scikit-learn's. Without shuffling, the folds are the same as scikit-learn's,
index by index.
"""

from collections.abc import Iterator
from dataclasses import dataclass, replace

import numpy as np

Split = tuple[np.ndarray, np.ndarray]


def _check_folds(k: int, n: int) -> None:
    if k < 2:
        raise ValueError(f"cross-validation needs at least 2 folds, not {k}")
    if k > n:
        raise ValueError(f"{k} folds cannot be cut from {n} samples")


def _splits(fold_of: np.ndarray, k: int) -> Iterator[Split]:
    for j in range(k):
        yield np.flatnonzero(fold_of != j), np.flatnonzero(fold_of == j)


@dataclass(frozen=True)
class KFold:
    """k folds of n // k samples each, the first n % k of them with one more.

    `seed` None keeps the order of the samples, so that each fold is a run of neighbours; a number shuffles
    them first.
    """

    k: int = 5
    seed: int | None = None

    def fold_of(self, n: int) -> np.ndarray:
        """The fold of each sample, from 0 to k - 1."""
        _check_folds(self.k, n)
        sizes = np.full(self.k, n // self.k)
        sizes[: n % self.k] += 1
        folds = np.repeat(np.arange(self.k), sizes)
        if self.seed is not None:
            folds = np.random.default_rng(self.seed).permutation(folds)
        return folds

    def split(self, X, y=None, groups=None) -> Iterator[Split]:
        """Pairs of index arrays: the training part and the validation fold."""
        yield from _splits(self.fold_of(len(X)), self.k)

    def get_n_splits(self, X=None, y=None, groups=None) -> int:
        return self.k


@dataclass(frozen=True)
class StratifiedKFold:
    """k folds that each hold about the same share of every class.

    The labels are sorted by class and dealt to the folds one at a time, like cards: fold j receives the
    labels j, j + k, j + 2k and so on. The sizes of two folds differ by at most one, and so do their counts
    of each class. The deal only decides how many samples of a class go to each fold; the samples then fill
    the folds in their order, or in a shuffled order when `seed` is a number.
    """

    k: int = 5
    seed: int | None = None

    def counts(self, y) -> tuple[np.ndarray, np.ndarray]:
        """The classes in the order they first appear, and how many samples of each class go to each fold."""
        y = np.asarray(y)
        _check_folds(self.k, len(y))
        classes, first = np.unique(y, return_index=True)
        classes = classes[np.argsort(first)]
        totals = np.array([np.count_nonzero(y == c) for c in classes])
        if totals.min() < self.k:
            rare = classes[np.argmin(totals)]
            raise ValueError(
                f"class {rare} has {totals.min()} samples, fewer than the {self.k} folds"
            )
        deck = np.repeat(np.arange(len(classes)), totals)
        hands = [
            np.bincount(deck[j :: self.k], minlength=len(classes))
            for j in range(self.k)
        ]
        return classes, np.array(hands)

    def fold_of(self, y) -> np.ndarray:
        y = np.asarray(y)
        classes, hands = self.counts(y)
        rng = None if self.seed is None else np.random.default_rng(self.seed)
        folds = np.empty(len(y), dtype=int)
        for c, label in enumerate(classes):
            places = np.repeat(np.arange(self.k), hands[:, c])
            folds[y == label] = places if rng is None else rng.permutation(places)
        return folds

    def split(self, X, y, groups=None) -> Iterator[Split]:
        yield from _splits(self.fold_of(y), self.k)

    def get_n_splits(self, X=None, y=None, groups=None) -> int:
        return self.k


@dataclass(frozen=True)
class RepeatedFolds:
    """The folds of `base` cut `times` times, with the seeds seed, seed + 1, seed + 2 and so on."""

    base: KFold | StratifiedKFold
    times: int = 5

    def __post_init__(self) -> None:
        if self.base.seed is None:
            raise ValueError("repeated folds need a seed, or every cut would be equal")

    def split(self, X, y=None, groups=None) -> Iterator[Split]:
        for r in range(self.times):
            yield from replace(self.base, seed=self.base.seed + r).split(X, y)

    def get_n_splits(self, X=None, y=None, groups=None) -> int:
        return self.times * self.base.k


def is_partition(splits: list[Split], n: int) -> bool:
    """Whether the validation folds are disjoint and cover the n samples, and each training part is the rest."""
    everything = np.arange(n)
    held_out = np.sort(np.concatenate([validation for _, validation in splits]))
    return np.array_equal(held_out, everything) and all(
        np.array_equal(np.sort(np.concatenate([train, validation])), everything)
        for train, validation in splits
    )
