"""A binary decision tree for classification, grown greedily: at each node, the question "feature <= threshold?"
whose two answers are the purest."""

from dataclasses import dataclass, field

import numpy as np

from trees.impurity import CRITERIA

LEAF = -1


@dataclass(frozen=True)
class Split:
    """The best cut of a node. `children` is the mean impurity of the two sides, weighted by their sizes, and
    `margin` how much worse the second best cut is: 0 means that the choice was a tie."""

    feature: int
    threshold: float
    children: float
    margin: float


def cuts(
    X: np.ndarray, onehot: np.ndarray, criterion: str, min_leaf: int = 1
) -> tuple[np.ndarray, np.ndarray]:
    """Every cut of every feature: the sorted values, and the weighted impurity of the two sides of the cut
    between the rows i and i + 1 (infinite when the two values are equal or a side has fewer than min_leaf).

    Each feature is sorted once, and cumulative counts give the classes on the left of every cut, so all the
    cuts of a node with n samples and d features cost O(d n log n) instead of O(d n^2).
    """
    n = len(X)
    order = np.argsort(X, axis=0, kind="stable")
    values = np.take_along_axis(X, order, axis=0)
    left = np.cumsum(onehot[order], axis=0)
    sides = np.stack([left[:-1], left[-1] - left[:-1]])
    size = np.arange(1, n)[:, np.newaxis]
    impure_left, impure_right = CRITERIA[criterion](sides)
    children = (size * impure_left + (n - size) * impure_right) / n
    allowed = (values[1:] > values[:-1]) & (size >= min_leaf) & (n - size >= min_leaf)
    # Rounded, so that two cuts that are equally good stay equal in floating point.
    return values, np.where(allowed, np.round(children, 12), np.inf)


def best_split(
    X: np.ndarray, onehot: np.ndarray, criterion: str, min_leaf: int = 1
) -> Split | None:
    """The purest cut, or None when no cut is allowed. A tie goes to the first feature, then to the lowest
    threshold."""
    if len(X) < 2:
        return None
    values, children = cuts(X, onehot, criterion, min_leaf)
    flat = children.T.ravel()
    at = int(np.argmin(flat))
    if not np.isfinite(flat[at]):
        return None
    feature, row = divmod(at, len(children))
    low, high = values[row, feature], values[row + 1, feature]
    threshold = low + (high - low) / 2
    best = float(flat[at])
    flat[at] = np.inf
    return Split(
        feature,
        float(threshold if threshold < high else low),
        best,
        float(flat.min()) - best,
    )


@dataclass
class DecisionTree:
    """The nodes are rows of arrays, the root first and the left child before the right one.

    - max_depth: how many questions a path may ask; None for no limit;
    - min_samples_split: a smaller node becomes a leaf;
    - min_samples_leaf: a cut that leaves fewer samples on a side is not allowed;
    - max_features: how many features each node may look at, drawn anew for each node; None for all of them.

    A node with an allowed cut is split even when the cut gains nothing, because the next one may: it is how a
    tree learns an exclusive or.
    """

    criterion: str = "gini"
    max_depth: int | None = None
    min_samples_split: int = 2
    min_samples_leaf: int = 1
    max_features: int | None = None
    seed: int = 0

    classes_: np.ndarray = field(init=False, repr=False)
    feature_: np.ndarray = field(init=False, repr=False)
    threshold_: np.ndarray = field(init=False, repr=False)
    left_: np.ndarray = field(init=False, repr=False)
    right_: np.ndarray = field(init=False, repr=False)
    impurity_: np.ndarray = field(init=False, repr=False)
    counts_: np.ndarray = field(init=False, repr=False)
    margin_: np.ndarray = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.criterion not in CRITERIA:
            raise ValueError(
                f"the criterion must be one of {', '.join(CRITERIA)}, not {self.criterion!r}"
            )
        for name, least in (
            ("max_depth", 1),
            ("min_samples_split", 2),
            ("min_samples_leaf", 1),
            ("max_features", 1),
        ):
            value = getattr(self, name)
            if value is not None and value < least:
                raise ValueError(f"{name} must be at least {least}, not {value}")

    def fit(self, X: np.ndarray, y: np.ndarray) -> "DecisionTree":
        classes, codes = np.unique(y, return_inverse=True)
        return self.grow(
            np.asarray(X, dtype=float),
            np.eye(len(classes))[codes],
            classes,
            np.random.default_rng(self.seed),
        )

    def grow(
        self,
        X: np.ndarray,
        onehot: np.ndarray,
        classes: np.ndarray,
        rng: np.random.Generator,
    ) -> "DecisionTree":
        """fit, with the labels as rows of 0 and 1. A forest calls it, since a bootstrap sample may miss a class."""
        if len(X) == 0 or len(X) != len(onehot):
            raise ValueError(
                f"a tree needs as many samples as labels, and at least one; not {len(X)} and {len(onehot)}"
            )
        self.classes_ = classes
        self.n_features_ = X.shape[1]
        nodes: list[list] = []  # feature, threshold, left, right, margin
        counts: list[np.ndarray] = []
        stack = [(np.arange(len(X)), 0, LEAF, 2)]  # samples, depth, parent, side
        while stack:
            members, depth, parent, side = stack.pop()
            here = len(nodes)
            if parent != LEAF:
                nodes[parent][side] = here
            total = onehot[members].sum(axis=0)
            nodes.append([LEAF, np.nan, LEAF, LEAF, np.nan])
            counts.append(total)
            if (
                np.count_nonzero(total) < 2
                or len(members) < self.min_samples_split
                or depth == self.max_depth
            ):
                continue
            split = self._choose(X[members], onehot[members], rng)
            if split is None:
                continue
            nodes[here][0] = split.feature
            nodes[here][1] = split.threshold
            nodes[here][4] = split.margin
            goes_left = X[members, split.feature] <= split.threshold
            stack.append((members[~goes_left], depth + 1, here, 3))
            stack.append((members[goes_left], depth + 1, here, 2))
        columns = list(zip(*nodes, strict=True))
        self.feature_, self.left_, self.right_ = (
            np.array(columns[i], dtype=int) for i in (0, 2, 3)
        )
        self.threshold_, self.margin_ = (
            np.array(columns[i], dtype=float) for i in (1, 4)
        )
        self.counts_ = np.array(counts)
        self.impurity_ = CRITERIA[self.criterion](self.counts_)
        return self

    def _choose(
        self, X: np.ndarray, onehot: np.ndarray, rng: np.random.Generator
    ) -> Split | None:
        d = X.shape[1]
        if self.max_features is None:
            return best_split(X, onehot, self.criterion, self.min_samples_leaf)
        m = min(self.max_features, d)
        # m features at random, kept in the order drawn, so that a tie does not favour the first columns. When
        # none of them has an allowed cut, the next ones are tried one at a time.
        order = rng.permutation(d)
        for drawn in (order[:m], *order[m:, np.newaxis]):
            split = best_split(
                X[:, drawn], onehot, self.criterion, self.min_samples_leaf
            )
            if split is not None:
                return Split(
                    int(drawn[split.feature]),
                    split.threshold,
                    split.children,
                    split.margin,
                )
        return None

    @property
    def n_nodes(self) -> int:
        return len(self.feature_)

    @property
    def n_leaves(self) -> int:
        return int(np.count_nonzero(self.feature_ == LEAF))

    @property
    def depths(self) -> np.ndarray:
        """The depth of each node, 0 for the root. A child comes after its parent, so one pass is enough."""
        depths = np.zeros(self.n_nodes, dtype=int)
        for node in np.flatnonzero(self.feature_ != LEAF):
            depths[[self.left_[node], self.right_[node]]] = depths[node] + 1
        return depths

    @property
    def depth(self) -> int:
        return int(self.depths.max())

    def apply(self, X: np.ndarray) -> np.ndarray:
        """The leaf that each sample reaches. All the samples go down one level at a time."""
        X = np.asarray(X, dtype=float)
        at = np.zeros(len(X), dtype=int)
        rows = np.arange(len(X))
        while True:
            rows = rows[self.feature_[at[rows]] != LEAF]
            if len(rows) == 0:
                return at
            nodes = at[rows]
            goes_left = X[rows, self.feature_[nodes]] <= self.threshold_[nodes]
            at[rows] = np.where(goes_left, self.left_[nodes], self.right_[nodes])

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """The shares of the classes among the training samples of the leaf."""
        counts = self.counts_[self.apply(X)]
        return counts / counts.sum(axis=1, keepdims=True)

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.classes_[np.argmax(self.predict_proba(X), axis=1)]

    @property
    def feature_importances_(self) -> np.ndarray:
        """The decrease of impurity that each feature brought, each node weighted by its share of the samples,
        divided by the total, so that they add up to 1 (all 0 when the tree is a single leaf)."""
        sizes = self.counts_.sum(axis=1)
        importance = np.zeros(self.n_features_)
        for node in np.flatnonzero(self.feature_ != LEAF):
            left, right = self.left_[node], self.right_[node]
            importance[self.feature_[node]] += (
                sizes[node] * self.impurity_[node]
                - sizes[left] * self.impurity_[left]
                - sizes[right] * self.impurity_[right]
            ) / sizes[0]
        total = importance.sum()
        return importance / total if total > 0 else importance
