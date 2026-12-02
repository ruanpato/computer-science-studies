"""The same models of scikit-learn, on the same data and the same split."""

from dataclasses import dataclass

import numpy as np

from trees.data import Dataset, Standardiser, stratified_split
from trees.forest import RandomForest
from trees.knn import KNearestNeighbours
from trees.tree import LEAF, DecisionTree


@dataclass(frozen=True)
class Walk:
    """The nodes of two trees visited side by side from the root. `equal` have the same split, or are both
    leaves, `ties` are nodes where the best cut was not the only one, and `different` the others. Below a tie and
    below a difference the trees are not compared, because their nodes may hold other samples."""

    equal: int
    ties: int
    different: int


def walk(ours: DecisionTree, theirs, scale: np.ndarray, tie: float = 1e-9) -> Walk:
    """Compare a fitted tree with a fitted DecisionTreeClassifier. A threshold is equal to within a millionth of
    `scale`, the range of each feature, since scikit-learn keeps the features with 32 bits."""
    tree = theirs.tree_
    equal = ties = different = 0
    stack = [(0, 0)]
    while stack:
        a, b = stack.pop()
        leaf_a, leaf_b = ours.feature_[a] == LEAF, tree.children_left[b] == -1
        same_samples = np.isclose(ours.impurity_[a], tree.impurity[b]) and (
            ours.counts_[a].sum() == tree.n_node_samples[b]
        )
        if leaf_a and leaf_b and same_samples:
            equal += 1
        elif not leaf_a and ours.margin_[a] <= tie:
            ties += 1
        elif (
            not leaf_a
            and not leaf_b
            and same_samples
            and ours.feature_[a] == tree.feature[b]
            and abs(ours.threshold_[a] - tree.threshold[b])
            <= 1e-6 * scale[ours.feature_[a]]
        ):
            equal += 1
            stack.append((ours.right_[a], tree.children_right[b]))
            stack.append((ours.left_[a], tree.children_left[b]))
        else:
            different += 1
    return Walk(equal, ties, different)


@dataclass(frozen=True)
class Row:
    """Two fitted models on the same test part: their accuracies, and the share of equal predictions."""

    model: str
    ours: float
    reference: float
    agreement: float
    detail: str


@dataclass(frozen=True)
class Parts:
    """A dataset cut in 75% for training and 25% for testing, with the standardised features of k-NN."""

    X: np.ndarray
    y: np.ndarray
    X_test: np.ndarray
    y_test: np.ndarray
    Z: np.ndarray
    Z_test: np.ndarray


def split(dataset: Dataset, seed: int) -> Parts:
    train, test = stratified_split(dataset.y, (0.75, 0.25), seed)
    X, X_test = dataset.X[train], dataset.X[test]
    scaler = Standardiser().fit(X)
    return Parts(
        X,
        dataset.y[train],
        X_test,
        dataset.y[test],
        scaler.transform(X),
        scaler.transform(X_test),
    )


def _row(name: str, ours, theirs, X: np.ndarray, y: np.ndarray, detail: str) -> Row:
    p, q = ours.predict(X), theirs.predict(X)
    return Row(
        name,
        float(np.mean(p == y)),
        float(np.mean(q == y)),
        float(np.mean(p == q)),
        detail,
    )


def compare(
    dataset: Dataset, seed: int = 2026, k: int = 5, n_trees: int = 100
) -> list[Row]:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.tree import DecisionTreeClassifier

    parts = split(dataset, seed)
    rows = []
    for metric in ("euclidean", "manhattan"):
        ours = KNearestNeighbours(k, metric).fit(parts.Z, parts.y)
        theirs = KNeighborsClassifier(k, metric=metric).fit(parts.Z, parts.y)
        gap = np.max(
            np.abs(
                ours.neighbours(parts.Z_test)[0] - theirs.kneighbors(parts.Z_test)[0]
            )
        )
        rows.append(
            _row(
                f"{k}-NN, {metric}",
                ours,
                theirs,
                parts.Z_test,
                parts.y_test,
                f"distances within {gap:.0e}",
            )
        )
    scale = np.ptp(parts.X, axis=0)
    for criterion in ("gini", "entropy"):
        for depth in (3, None):
            ours = DecisionTree(criterion, depth).fit(parts.X, parts.y)
            theirs = DecisionTreeClassifier(
                criterion=criterion, max_depth=depth, random_state=seed
            ).fit(parts.X, parts.y)
            seen = walk(ours, theirs, scale)
            rows.append(
                _row(
                    f"tree, {criterion}, {f'depth {depth}' if depth else 'no limit'}",
                    ours,
                    theirs,
                    parts.X_test,
                    parts.y_test,
                    f"{seen.equal} nodes equal, {seen.ties} ties, {seen.different} different",
                )
            )
    ours = RandomForest(n_trees, seed=seed).fit(parts.X, parts.y)
    theirs = RandomForestClassifier(n_trees, oob_score=True, random_state=seed).fit(
        parts.X, parts.y
    )
    rows.append(
        _row(
            f"forest of {n_trees} trees",
            ours,
            theirs,
            parts.X_test,
            parts.y_test,
            f"out-of-bag error {ours.oob_error_:.4f} and {1 - theirs.oob_score_:.4f}",
        )
    )
    return rows
