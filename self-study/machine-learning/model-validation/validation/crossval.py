"""Cross-validation and what is built on it: searches, nested cross-validation, learning and validation curves.

A model is given as a function without arguments that returns a new, unfitted one. Every fold calls it
again, so nothing learned on one training part can reach another.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, Protocol

import numpy as np

from validation.folds import Split


class Model(Protocol):
    def fit(self, X: np.ndarray, y: np.ndarray) -> Any: ...

    def predict(self, X: np.ndarray) -> np.ndarray: ...


Make = Callable[[], Model]


@dataclass(frozen=True)
class Metric:
    """The mean over the samples of `per_sample(y_true, y_pred)`."""

    name: str
    per_sample: Callable[[np.ndarray, np.ndarray], np.ndarray]
    greater_is_better: bool

    def __call__(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        return float(np.mean(self.per_sample(y_true, y_pred)))

    def best(self, values: np.ndarray) -> int:
        """The index of the best value; the first one when there is a tie."""
        return int(np.argmax(values) if self.greater_is_better else np.argmin(values))


ACCURACY = Metric("accuracy", lambda y, p: (y == p).astype(float), True)
MSE = Metric("mean squared error", lambda y, p: (y - p) ** 2, False)


@dataclass(frozen=True)
class Scores:
    """The value of a metric on the training part and on the validation fold of each split."""

    train: np.ndarray
    validation: np.ndarray

    @property
    def mean(self) -> float:
        return float(self.validation.mean())

    @property
    def spread(self) -> float:
        """The standard deviation of the validation values, with divisor k - 1."""
        return float(self.validation.std(ddof=1))


def _cut(folds, X: np.ndarray, y: np.ndarray) -> list[Split]:
    return list(folds.split(X, y))


def cross_validate(
    make: Make, X: np.ndarray, y: np.ndarray, folds, metric: Metric
) -> Scores:
    """Fit a new model on each training part, and measure it there and on the fold held out."""
    train_values, validation_values = [], []
    for train, validation in _cut(folds, X, y):
        model = make()
        model.fit(X[train], y[train])
        train_values.append(metric(y[train], model.predict(X[train])))
        validation_values.append(metric(y[validation], model.predict(X[validation])))
    return Scores(np.array(train_values), np.array(validation_values))


def out_of_fold(make: Make, X: np.ndarray, y: np.ndarray, folds) -> np.ndarray:
    """The prediction of each sample by the model that did not see it. The folds must partition the samples."""
    predictions = np.empty(len(y), dtype=np.asarray(y).dtype)
    seen = np.zeros(len(y), dtype=int)
    for train, validation in _cut(folds, X, y):
        model = make()
        model.fit(X[train], y[train])
        predictions[validation] = model.predict(X[validation])
        seen[validation] += 1
    if not np.all(seen == 1):
        raise ValueError("each sample must be in exactly one validation fold")
    return predictions


@dataclass(frozen=True)
class Candidate:
    """One setting a search may choose, with the family it belongs to."""

    name: str
    make: Make
    family: str = ""


@dataclass(frozen=True)
class Search:
    """`validation[c, j]` is the value of candidate c on fold j; `chosen` has the best mean."""

    candidates: Sequence[Candidate]
    validation: np.ndarray
    chosen: int

    @property
    def means(self) -> np.ndarray:
        return self.validation.mean(axis=1)

    @property
    def winner(self) -> Candidate:
        return self.candidates[self.chosen]


def search(
    candidates: Sequence[Candidate], X: np.ndarray, y: np.ndarray, folds, metric: Metric
) -> Search:
    """Score every candidate on the same folds and choose the best mean. On a tie the first one wins, so the
    candidates should go from the simplest to the most complex."""
    if not candidates:
        raise ValueError("a search needs at least one candidate")
    splits = _cut(folds, X, y)
    values = np.empty((len(candidates), len(splits)))
    for j, (train, validation) in enumerate(splits):
        for c, candidate in enumerate(candidates):
            model = candidate.make()
            model.fit(X[train], y[train])
            values[c, j] = metric(y[validation], model.predict(X[validation]))
    return Search(candidates, values, metric.best(values.mean(axis=1)))


@dataclass(frozen=True)
class NestedEstimate:
    """The candidate each outer fold chose, the inner score that chose it and its score on the outer fold."""

    chosen: list[Candidate]
    inner: np.ndarray
    outer: np.ndarray
    greater_is_better: bool

    @property
    def optimism(self) -> float:
        """How much better the scores that chose look than the scores on the outer folds; positive when the
        choice flattered itself."""
        gap = float(self.inner.mean() - self.outer.mean())
        return gap if self.greater_is_better else -gap


@dataclass(frozen=True)
class Nested:
    """`inner[i, c]` is the mean score of candidate c over the inner folds cut from the outer training part
    i, and `outer[i, c]` its score on the outer fold i, after a fit on the whole outer training part.

    Keeping both tables lets one run answer for any group of candidates: the estimate of a search over a
    family is the choice by `inner`, read in `outer`."""

    candidates: Sequence[Candidate]
    inner: np.ndarray
    outer: np.ndarray
    metric: Metric

    def estimate(self, family: str | None = None) -> NestedEstimate:
        """The nested estimate of the search over all the candidates, or over one family."""
        group = [
            c
            for c, candidate in enumerate(self.candidates)
            if family is None or candidate.family == family
        ]
        if not group:
            raise ValueError(f"no candidate belongs to the family {family!r}")
        rows = range(len(self.inner))
        chosen = [group[self.metric.best(self.inner[i, group])] for i in rows]
        return NestedEstimate(
            [self.candidates[c] for c in chosen],
            self.inner[rows, chosen],
            self.outer[rows, chosen],
            self.metric.greater_is_better,
        )


def nested(
    candidates: Sequence[Candidate],
    X: np.ndarray,
    y: np.ndarray,
    outer_folds,
    inner_folds,
    metric: Metric,
) -> Nested:
    """Nested cross-validation: each outer fold is held out from the search that its training part runs."""
    inner_table, outer_table = [], []
    for train, validation in _cut(outer_folds, X, y):
        inner_table.append(
            search(candidates, X[train], y[train], inner_folds, metric).means
        )
        row = []
        for candidate in candidates:
            model = candidate.make()
            model.fit(X[train], y[train])
            row.append(metric(y[validation], model.predict(X[validation])))
        outer_table.append(row)
    return Nested(candidates, np.array(inner_table), np.array(outer_table), metric)


@dataclass(frozen=True)
class Curve:
    """Scores against a quantity: `train[i, j]` and `validation[i, j]` for the value i and the fold j."""

    values: list
    train: np.ndarray
    validation: np.ndarray


def learning_curve(
    make: Make,
    X: np.ndarray,
    y: np.ndarray,
    sizes: Sequence[int],
    folds,
    metric: Metric,
    seed: int | None = 0,
) -> Curve:
    """The training and validation scores of models fitted on the first samples of each training part.

    The training part is shuffled with the seed (None keeps its order), and a larger size holds the samples
    of the smaller ones, so that a step along the curve only adds samples.
    """
    splits = _cut(folds, X, y)
    largest = min(len(train) for train, _ in splits)
    if not all(1 <= size <= largest for size in sizes):
        raise ValueError(f"the sizes must be from 1 to {largest}, not {list(sizes)}")
    train_values = np.empty((len(sizes), len(splits)))
    validation_values = np.empty_like(train_values)
    for j, (train, validation) in enumerate(splits):
        if seed is not None:
            train = np.random.default_rng((seed, j)).permutation(train)
        for i, size in enumerate(sizes):
            part = train[:size]
            model = make()
            model.fit(X[part], y[part])
            train_values[i, j] = metric(y[part], model.predict(X[part]))
            validation_values[i, j] = metric(
                y[validation], model.predict(X[validation])
            )
    return Curve(list(sizes), train_values, validation_values)


def validation_curve(
    make_with: Callable[[Any], Model],
    values: Sequence,
    X: np.ndarray,
    y: np.ndarray,
    folds,
    metric: Metric,
) -> Curve:
    """The training and validation scores of make_with(value) for each value of a setting, on the same folds."""
    splits = _cut(folds, X, y)
    scores = [
        cross_validate(lambda v=value: make_with(v), X, y, _Fixed(splits), metric)
        for value in values
    ]
    return Curve(
        list(values),
        np.array([s.train for s in scores]),
        np.array([s.validation for s in scores]),
    )


@dataclass(frozen=True)
class _Fixed:
    """Splits already cut, given back as they are."""

    splits: list[Split]

    def split(self, X=None, y=None) -> list[Split]:
        return self.splits
