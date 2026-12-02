"""The studies of the interface: the choice of k, what a forest averages, the out-of-bag error beside
cross-validation, the two importances, and the nested validation of the three families."""

from dataclasses import dataclass

import numpy as np

from trees import siblings  # noqa: F401  (puts validation on the path)
from trees.data import Dataset, load, pasture, pasture_grid, reached
from trees.forest import RandomForest
from trees.importance import Permutation, permutation_importance
from trees.knn import KNearestNeighbours
from trees.reference import split
from trees.tree import DecisionTree

from validation import (  # isort: skip
    ACCURACY,
    Candidate,
    Pipeline,
    Standardise,
    StratifiedKFold,
    cross_validate,
    nested,
)
from validation.case_study import SEED as STUDY_SEED, candidates, cut  # isort: skip

KS = (1, 3, 5, 9, 15, 25, 45)


@dataclass(frozen=True)
class NeighboursRow:
    """The accuracy for one k on the training parts and on the folds held out, with standardised features by two
    distances, and on the folds with the features as they come."""

    k: int
    train: float
    euclidean: float
    manhattan: float
    unscaled: float


def scaled_knn(k: int, metric: str = "euclidean", weights: str = "uniform") -> Pipeline:
    return Pipeline(Standardise(), KNearestNeighbours(k, metric, weights=weights))


def neighbours_table(dataset: Dataset, ks=KS, seed: int = 2026) -> list[NeighboursRow]:
    """5 stratified folds of the training part, 75% of the dataset."""
    parts = split(dataset, seed)
    folds = StratifiedKFold(5, seed)
    rows = []
    for k in ks:
        a, b, c = (
            cross_validate(make, parts.X, parts.y, folds, ACCURACY)
            for make in (
                lambda k=k: scaled_knn(k),
                lambda k=k: scaled_knn(k, "manhattan"),
                lambda k=k: KNearestNeighbours(k),
            )
        )
        rows.append(NeighboursRow(k, float(a.train.mean()), a.mean, b.mean, c.mean))
    return rows


@dataclass(frozen=True)
class ForestRow:
    """Forests whose nodes look at `features` features. `tree` is the mean accuracy of one tree, `likeness` the
    share of test samples on which two trees say the same, on average over the pairs, and `forest` the accuracy
    of all the trees together."""

    features: int
    tree: float
    likeness: float
    forest: float
    oob: float


def likeness(predictions: np.ndarray) -> float:
    """The mean, over the pairs of rows, of the share of columns where the two rows are equal."""
    trees, samples = predictions.shape
    same = 0.0
    for label in np.unique(predictions):
        votes = np.sum(predictions == label, axis=0)
        same += np.sum(votes * (votes - 1))
    return float(same / (samples * trees * (trees - 1)))


def feature_counts(d: int) -> list[int]:
    """1, the square root, a third, two thirds and all of d features, without repetitions."""
    return sorted({1, int(np.sqrt(d)), max(1, d // 3), max(1, 2 * d // 3), d})


def forest_table(
    dataset: Dataset, n_trees: int = 100, seed: int = 2026
) -> list[ForestRow]:
    parts = split(dataset, seed)
    rows = []
    for m in feature_counts(parts.X.shape[1]):
        forest = RandomForest(n_trees, max_features=m, seed=seed).fit(parts.X, parts.y)
        each = np.array([tree.predict(parts.X_test) for tree in forest.trees_])
        rows.append(
            ForestRow(
                m,
                float(np.mean(each == parts.y_test)),
                likeness(each),
                float(np.mean(forest.predict(parts.X_test) == parts.y_test)),
                forest.oob_error_,
            )
        )
    return rows


STAGES = (1, 5, 10, 25, 50, 100, 200)


@dataclass(frozen=True)
class OutOfBag:
    """Three estimates of the error of a forest of the first 1, 2, 3, ... trees. `voted[t]` is the share of the
    training samples that at least one of the first t + 1 trees has not seen."""

    oob: np.ndarray
    folds: np.ndarray
    test: np.ndarray
    voted: np.ndarray


def out_of_bag(dataset: Dataset, n_trees: int = 200, seed: int = 2026) -> OutOfBag:
    """The out-of-bag error of a forest on the training part, the error of 5 stratified folds of the same part,
    which costs five forests more, and the error on the test part."""
    parts = split(dataset, seed)
    forest = RandomForest(n_trees, seed=seed).fit(parts.X, parts.y)
    wrong = np.zeros(n_trees)
    for train, held_out in StratifiedKFold(5, seed).split(parts.X, parts.y):
        other = RandomForest(n_trees, seed=seed).fit(parts.X[train], parts.y[train])
        stages = other.staged_proba(parts.X[held_out])
        for t, proba in enumerate(stages):
            said = other.classes_[np.argmax(proba, axis=1)]
            wrong[t] += np.count_nonzero(said != parts.y[held_out])
    test = [
        np.mean(forest.classes_[np.argmax(proba, axis=1)] != parts.y_test)
        for proba in forest.staged_proba(parts.X_test)
    ]
    voted = np.logical_or.accumulate(forest.out_of_bag_, axis=0).mean(axis=1)
    return OutOfBag(
        forest.staged_oob_error(), wrong / len(parts.y), np.array(test), voted
    )


@dataclass(frozen=True)
class Importances:
    """For each feature, the importance by impurity, and by permutation on the training and on the test part."""

    names: list[str]
    n_trees: int
    impurity: np.ndarray
    train: Permutation
    test: Permutation


def importances(
    dataset: Dataset, n_trees: int = 100, repeats: int = 20, seed: int = 2026
) -> Importances:
    parts = split(dataset, seed)
    forest = RandomForest(n_trees, seed=seed).fit(parts.X, parts.y)
    return Importances(
        dataset.feature_names,
        n_trees,
        forest.feature_importances_,
        permutation_importance(forest, parts.X, parts.y, repeats, seed),
        permutation_importance(forest, parts.X_test, parts.y_test, repeats, seed),
    )


MAP_MODELS = {
    "1-nn": lambda: KNearestNeighbours(1),
    "15-nn": lambda: KNearestNeighbours(15),
    "stump": lambda: DecisionTree(max_depth=1),
    "small-tree": lambda: DecisionTree(max_depth=5, min_samples_leaf=5),
    "full-tree": lambda: DecisionTree(),
    "forest": lambda: RandomForest(100, seed=1),
}


@dataclass(frozen=True)
class Map:
    """What a model says on a grid over the pasture, 1 for eaten, and the share of the area where it agrees with
    the rope: 1 is the perfect answer, whatever the noise of the hats."""

    cells: np.ndarray
    training: float
    agreement: float


def pasture_map(name: str, seed: int = 111, columns: int = 48, rows: int = 24) -> Map:
    hats = pasture(seed=seed)
    model = MAP_MODELS[name]().fit(hats.X, hats.y)
    fine = pasture_grid(120, 120)
    return Map(
        model.predict(pasture_grid(columns, rows)).reshape(rows, columns),
        float(np.mean(model.predict(hats.X) == hats.y)),
        float(np.mean(model.predict(fine) == reached(fine))),
    )


@dataclass(frozen=True)
class Family:
    """The nested estimate of a family: the mean and the spread over the outer folds, the mean of the inner
    scores that chose, and the setting that each outer fold chose."""

    name: str
    settings: int
    estimate: float
    spread: float
    inner: float
    chosen: list[str]


def family_candidates(n_trees: int = 50) -> list[Candidate]:
    """The settings of the three families of this work, each from the simplest to the most complex."""
    options = [
        Candidate(
            f"k={k}, {metric}", lambda k=k, metric=metric: scaled_knn(k, metric), "k-NN"
        )
        for k in (25, 15, 9, 5, 3, 1)
        for metric in ("euclidean", "manhattan")
    ]
    options += [
        Candidate(
            f"{criterion}, {f'depth {depth}' if depth else 'no limit'}, leaves of {leaf}",
            lambda c=criterion, d=depth, leaf=leaf: DecisionTree(
                c, d, min_samples_leaf=leaf
            ),
            "tree",
        )
        for depth in (2, 4, None)
        for leaf in (5, 1)
        for criterion in ("gini", "entropy")
    ]
    options += [
        Candidate(
            f"{m} features",
            lambda m=m: RandomForest(n_trees, max_features=m, seed=1),
            f"forest of {n_trees}",
        )
        for m in (2, 5, 10)
    ]
    return options


def validate(dataset: str = "breast-cancer", n_trees: int = 50) -> list[Family]:
    """Nested cross-validation on the development part of the case study of the model validation work, with its
    seeds and so its folds, and the logistic regression of that study as one more family. The part held out in
    that study is not read."""
    data = load(dataset)
    development, _ = cut(data.y)
    X, y = data.X[development], data.y[development]
    linear = [c for c in candidates(X.shape[1]) if c.family == "logistic"]
    table = nested(
        family_candidates(n_trees) + linear,
        X,
        y,
        StratifiedKFold(5, STUDY_SEED),
        StratifiedKFold(5, STUDY_SEED + 1),
        ACCURACY,
    )
    families = []
    for name in dict.fromkeys(c.family for c in table.candidates):
        found = table.estimate(name)
        families.append(
            Family(
                name,
                sum(c.family == name for c in table.candidates),
                float(found.outer.mean()),
                float(found.outer.std(ddof=1)),
                float(found.inner.mean()),
                [c.name for c in found.chosen],
            )
        )
    return families
