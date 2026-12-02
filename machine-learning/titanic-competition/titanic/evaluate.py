"""Cross-validation with fixed seeds: the comparison of models, the search for hyperparameters under a fixed
budget, the learning curve, the importance of each raw column and the analysis of errors.

All the splits are stratified, so each fold keeps the share of survivors of the whole list. With the same
seed, the same data and the same library versions, every number is the same on every run.
"""

from __future__ import annotations

import time
from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np
from scipy.stats import loguniform, randint, uniform
from sklearn.inspection import permutation_importance
from sklearn.model_selection import (
    RandomizedSearchCV,
    RepeatedStratifiedKFold,
    StratifiedKFold,
    cross_val_predict,
    cross_validate,
    learning_curve,
)

from titanic.features import (
    BASIC,
    COLUMN,
    ENGINEERED,
    RAW,
    family_kind,
    raw_title,
    title_group,
)
from titanic.models import MODELS, SEED, build


def splitter(folds: int = 5, repeats: int = 5, seed: int = SEED) -> object:
    """Stratified k-fold with shuffling, repeated with other shuffles when repeats > 1."""
    if repeats > 1:
        return RepeatedStratifiedKFold(
            n_splits=folds, n_repeats=repeats, random_state=seed
        )
    return StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed)


@dataclass
class Score:
    name: str
    test: np.ndarray
    train: np.ndarray
    seconds: float
    columns: tuple[str, ...] = ()

    @property
    def mean(self) -> float:
        return float(self.test.mean())

    @property
    def std(self) -> float:
        return float(self.test.std(ddof=1)) if len(self.test) > 1 else 0.0

    @property
    def gap(self) -> float:
        """Mean training accuracy minus mean validation accuracy."""
        return float(self.train.mean() - self.test.mean()) + 0.0


def score(
    X: np.ndarray,
    y: Sequence[int],
    name: str,
    folds: int = 5,
    repeats: int = 5,
    seed: int = SEED,
    columns: Sequence[str] = ENGINEERED,
    jobs: int = 1,
) -> Score:
    """The accuracy of one model on each validation fold, and on its training folds."""
    start = time.perf_counter()
    result = cross_validate(
        build(name, seed, columns),
        X,
        np.asarray(y),
        cv=splitter(folds, repeats, seed),
        scoring="accuracy",
        return_train_score=True,
        n_jobs=jobs,
    )
    return Score(
        name,
        result["test_score"],
        result["train_score"],
        time.perf_counter() - start,
        tuple(columns),
    )


def compare(
    X: np.ndarray,
    y: Sequence[int],
    names: Sequence[str] = tuple(MODELS),
    folds: int = 5,
    repeats: int = 5,
    seed: int = SEED,
    columns: Sequence[str] = ENGINEERED,
    jobs: int = 1,
) -> list[Score]:
    """Every model on the same folds, the best mean first; ties keep the order of names."""
    scores = [score(X, y, n, folds, repeats, seed, columns, jobs) for n in names]
    return sorted(scores, key=lambda s: -s.mean)


def ablation(
    X: np.ndarray,
    y: Sequence[int],
    name: str,
    folds: int = 5,
    repeats: int = 5,
    seed: int = SEED,
    jobs: int = 1,
) -> list[Score]:
    """The model on the basic features, on the engineered ones, and on the engineered ones without each
    feature that the basic set does not have; each Score keeps its columns."""
    runs: list[tuple[str, tuple[str, ...]]] = [
        ("basic", BASIC),
        ("engineered", ENGINEERED),
    ]
    for feature in ENGINEERED:
        if feature not in BASIC:
            runs.append(
                (f"without {feature}", tuple(c for c in ENGINEERED if c != feature))
            )
    results = []
    for label, columns in runs:
        s = score(X, y, name, folds, repeats, seed, columns, jobs)
        s.name = label
        results.append(s)
    return results


SEARCH_SPACES: dict[str, dict[str, object]] = {
    "logistic": {"model__C": loguniform(1e-3, 1e2)},
    "knn": {
        "model__n_neighbors": randint(3, 40),
        "model__weights": ["uniform", "distance"],
    },
    "svm": {"model__C": loguniform(1e-2, 1e2), "model__gamma": loguniform(1e-3, 1e0)},
    "tree": {
        "model__max_depth": randint(2, 12),
        "model__min_samples_leaf": randint(1, 20),
    },
    "forest": {
        "model__n_estimators": randint(100, 500),
        "model__max_depth": randint(3, 12),
        "model__min_samples_leaf": randint(1, 10),
        "model__max_features": ["sqrt", "log2", None],
    },
    "boosting": {
        "model__n_estimators": randint(50, 400),
        "model__max_depth": randint(2, 6),
        "model__learning_rate": loguniform(1e-2, 3e-1),
        "model__subsample": uniform(0.5, 0.5),
    },
}


@dataclass
class Search:
    name: str
    budget: int
    best_params: dict[str, object]
    best_inner: float
    default: Score
    nested: np.ndarray = field(default_factory=lambda: np.zeros(0))
    seconds: float = 0.0


def search(
    X: np.ndarray,
    y: Sequence[int],
    name: str,
    budget: int = 20,
    folds: int = 5,
    seed: int = SEED,
    nested: bool = True,
    jobs: int = 1,
) -> Search:
    """A random search of budget settings of one model, each scored by stratified k-fold. The best inner
    score is optimistic, since the same folds chose the setting; with nested=True, the whole search is
    repeated inside each outer fold and scored on data it never saw."""
    if name not in SEARCH_SPACES:
        raise KeyError(
            f"no search space for {name!r}; there is one for: {', '.join(SEARCH_SPACES)}"
        )
    y = np.asarray(y)
    start = time.perf_counter()

    def searcher(inner_seed: int) -> RandomizedSearchCV:
        return RandomizedSearchCV(
            build(name, seed),
            SEARCH_SPACES[name],
            n_iter=budget,
            scoring="accuracy",
            cv=StratifiedKFold(n_splits=folds, shuffle=True, random_state=inner_seed),
            random_state=seed,
            n_jobs=jobs,
        )

    full = searcher(seed).fit(X, y)
    outer_scores = np.zeros(0)
    if nested:
        outer = StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed + 1)
        outer_scores = np.array(
            [
                searcher(seed).fit(X[train], y[train]).score(X[test], y[test])
                for train, test in outer.split(X, y)
            ]
        )
    default = score(X, y, name, folds, 1, seed, jobs=jobs)
    return Search(
        name,
        budget,
        {
            k.removeprefix("model__"): _plain(v)
            for k, v in sorted(full.best_params_.items())
        },
        float(full.best_score_),
        default,
        outer_scores,
        time.perf_counter() - start,
    )


def _plain(value: object) -> object:
    if isinstance(value, np.generic):
        return value.item()
    return value


@dataclass
class Curve:
    sizes: np.ndarray
    train_mean: np.ndarray
    train_std: np.ndarray
    test_mean: np.ndarray
    test_std: np.ndarray


def curve(
    X: np.ndarray,
    y: Sequence[int],
    name: str,
    folds: int = 5,
    seed: int = SEED,
    points: int = 8,
    jobs: int = 1,
) -> Curve:
    """Training and validation accuracy as the training folds grow from 10% to all of their rows."""
    sizes, train, test = learning_curve(
        build(name, seed),
        X,
        np.asarray(y),
        train_sizes=np.linspace(0.1, 1.0, points),
        cv=StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed),
        scoring="accuracy",
        n_jobs=jobs,
    )
    return Curve(
        sizes,
        train.mean(axis=1),
        train.std(axis=1),
        test.mean(axis=1),
        test.std(axis=1),
    )


def importance(
    X: np.ndarray,
    y: Sequence[int],
    name: str,
    folds: int = 5,
    seed: int = SEED,
    shuffles: int = 10,
) -> list[tuple[str, float, float]]:
    """How much the validation accuracy drops when one raw column is shuffled among the passengers of the
    validation fold, averaged over the folds and the shuffles; (column, mean drop, standard deviation),
    the largest drop first. A column the pipeline does not read, as the ticket, drops nothing."""
    y = np.asarray(y)
    drops = []
    for train, test in StratifiedKFold(
        n_splits=folds, shuffle=True, random_state=seed
    ).split(X, y):
        model = build(name, seed).fit(X[train], y[train])
        result = permutation_importance(
            model,
            X[test],
            y[test],
            scoring="accuracy",
            n_repeats=shuffles,
            random_state=seed,
        )
        drops.append(result.importances)
    stacked = np.concatenate(drops, axis=1)
    rows = [
        (RAW[i], float(stacked[i].mean()), float(stacked[i].std()))
        for i in range(len(RAW))
    ]
    return sorted(rows, key=lambda r: (-r[1], r[0]))


@dataclass
class Errors:
    predicted: np.ndarray
    confusion: np.ndarray
    groups: dict[str, list[tuple[str, int, float, float]]]

    @property
    def accuracy(self) -> float:
        return float(np.trace(self.confusion) / self.confusion.sum())


def errors(
    X: np.ndarray,
    y: Sequence[int],
    name: str,
    folds: int = 5,
    seed: int = SEED,
) -> Errors:
    """Out-of-fold predictions of one model: each passenger is predicted by the model fitted without the
    fold that holds them. Returns the confusion matrix (rows: what happened, columns: what was predicted)
    and, for each grouping, (group, passengers, survival rate, accuracy)."""
    y = np.asarray(y)
    predicted = cross_val_predict(
        build(name, seed),
        X,
        y,
        cv=StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed),
    )
    confusion = np.zeros((2, 2), dtype=int)
    for truth, guess in zip(y, predicted, strict=True):
        confusion[truth, guess] += 1
    keys = {
        "sex and class": lambda r: f"{r[COLUMN['sex']]}, class {r[COLUMN['pclass']]}",
        "title": lambda r: title_group(raw_title(r[COLUMN["name"]])),
        "family": lambda r: family_kind(
            int(r[COLUMN["sibsp"]]) + int(r[COLUMN["parch"]]) + 1
        ),
    }
    groups = {}
    for label, key in keys.items():
        values = np.array([key(r) for r in X], dtype=object)
        rows = []
        for value in sorted(set(values)):
            mask = values == value
            rows.append(
                (
                    str(value),
                    int(mask.sum()),
                    float(y[mask].mean()),
                    float((predicted[mask] == y[mask]).mean()),
                )
            )
        groups[label] = rows
    return Errors(predicted, confusion, groups)
