"""The comparison with scikit-learn on the same data.

Ties are where two right programs may differ: scikit-learn looks at the features in a random order, and this work
in the order of the columns. So the trees are compared node by node down to the first tie of each path.
"""

import unittest

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance as sklearn_permutation
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

from trees.data import load, ten_hats, wardrobe
from trees.forest import RandomForest
from trees.importance import permutation_importance
from trees.knn import KNearestNeighbours
from trees.reference import compare, split, walk
from trees.tree import DecisionTree


class Neighbours(unittest.TestCase):
    def test_neighbours_and_votes_are_the_same(self) -> None:
        """With three classes of random points, for every distance, both weights and several k: the same
        neighbours, the same distances and the same probabilities."""
        rng = np.random.default_rng(1)
        X, y = rng.normal(size=(150, 4)), rng.integers(0, 3, 150)
        new = rng.normal(size=(60, 4))
        for metric in ("euclidean", "manhattan", "chebyshev", "minkowski"):
            for weights in ("uniform", "distance"):
                for k in (1, 4, 15):
                    with self.subTest(metric=metric, weights=weights, k=k):
                        ours = KNearestNeighbours(k, metric, 3, weights).fit(X, y)
                        theirs = KNeighborsClassifier(
                            k, metric=metric, p=3, weights=weights
                        ).fit(X, y)
                        distances, indices = ours.neighbours(new)
                        other = theirs.kneighbors(new)
                        np.testing.assert_allclose(distances, other[0], atol=1e-9)
                        np.testing.assert_array_equal(indices, other[1])
                        np.testing.assert_allclose(
                            ours.predict_proba(new),
                            theirs.predict_proba(new),
                            atol=1e-9,
                        )


class Trees(unittest.TestCase):
    def test_the_ten_hats_have_the_same_tree_node_by_node(self) -> None:
        """No tie anywhere, so the numbers of the nodes, the features, the thresholds and the counts are equal."""
        hats = ten_hats()
        for criterion in ("gini", "entropy"):
            ours = DecisionTree(criterion).fit(hats.X, hats.y)
            theirs = DecisionTreeClassifier(criterion=criterion, random_state=0).fit(
                hats.X, hats.y
            )
            self.assertGreater(np.nanmin(ours.margin_), 0.01)
            np.testing.assert_array_equal(
                ours.feature_ >= 0, theirs.tree_.children_left >= 0
            )
            inner = ours.feature_ >= 0
            np.testing.assert_array_equal(
                ours.feature_[inner], theirs.tree_.feature[inner]
            )
            np.testing.assert_allclose(
                ours.threshold_[inner], theirs.tree_.threshold[inner]
            )
            np.testing.assert_allclose(ours.impurity_, theirs.tree_.impurity, atol=1e-9)
            np.testing.assert_allclose(
                ours.feature_importances_, theirs.feature_importances_
            )

    def test_the_same_splits_wherever_the_best_one_is_unique(self) -> None:
        """300 random trees with random limits: thousands of nodes are equal and not one differs without a tie."""
        rng = np.random.default_rng(6)
        equal = ties = 0
        for _ in range(300):
            n, d = int(rng.integers(20, 150)), int(rng.integers(1, 6))
            X = rng.normal(size=(n, d))
            y = np.digitize(X[:, 0] + rng.normal(0, 0.7, n), [-0.5, 0.6])
            criterion = ("gini", "entropy")[int(rng.integers(2))]
            depth, leaf = int(rng.integers(1, 9)), int(rng.integers(1, 9))
            ours = DecisionTree(criterion, depth, min_samples_leaf=leaf).fit(X, y)
            theirs = DecisionTreeClassifier(
                criterion=criterion,
                max_depth=depth,
                min_samples_leaf=leaf,
                random_state=0,
            ).fit(X, y)
            seen = walk(ours, theirs, np.ptp(X, axis=0))
            self.assertEqual(seen.different, 0)
            equal += seen.equal
            ties += seen.ties
        self.assertGreater(equal, 2000)
        self.assertLess(ties, equal / 4)

    def test_the_walk_notices_a_different_tree(self) -> None:
        """The check itself is checked: trees of two criteria on the same loaves have splits that differ."""
        loaves = load("sourdough")
        ours = DecisionTree("gini", 4).fit(loaves.X, loaves.y)
        theirs = DecisionTreeClassifier(
            criterion="entropy", max_depth=4, random_state=0
        ).fit(loaves.X, loaves.y)
        self.assertGreater(walk(ours, theirs, np.ptp(loaves.X, axis=0)).different, 0)

    def test_no_split_differs_on_the_public_datasets(self) -> None:
        """On Breast Cancer Wisconsin and on the digits, the comparison of the interface finds no node that
        differs without a tie, and the neighbours answer alike."""
        for name in ("breast-cancer", "digits"):
            rows = compare(load(name), n_trees=20)
            for row in rows:
                if row.model.startswith("tree"):
                    self.assertTrue(row.detail.endswith(" 0 different"), row)
                elif "NN" in row.model:
                    self.assertGreaterEqual(row.agreement, 0.99, row)


class Forests(unittest.TestCase):
    def test_the_accuracy_is_that_of_the_reference(self) -> None:
        """The trees cannot be equal, since the generators differ, so the mean accuracy over four forests is
        compared: within two points of scikit-learn's on both public datasets, and so is the out-of-bag error."""
        for name in ("breast-cancer", "digits"):
            parts = split(load(name), 2026)
            gaps = []
            for seed in range(4):
                ours = RandomForest(40, seed=seed).fit(parts.X, parts.y)
                theirs = RandomForestClassifier(
                    40, oob_score=True, random_state=seed
                ).fit(parts.X, parts.y)
                gaps.append(
                    [
                        np.mean(ours.predict(parts.X_test) == parts.y_test)
                        - theirs.score(parts.X_test, parts.y_test),
                        1 - ours.oob_error_ - theirs.oob_score_,
                    ]
                )
            self.assertLess(np.abs(np.mean(gaps, axis=0)).max(), 0.02, name)

    def test_both_importances_are_those_of_the_reference(self) -> None:
        """On the wardrobe: by impurity, the mean of six forests differs by less than 0.03; by permutation, the
        same forest shuffled by both programs differs by less than a point of accuracy."""
        hats = wardrobe()
        parts = split(hats, 2026)
        ours, theirs = [], []
        for seed in range(6):
            forest = RandomForest(40, seed=seed).fit(parts.X, parts.y)
            other = RandomForestClassifier(40, random_state=seed).fit(parts.X, parts.y)
            ours.append(forest.feature_importances_)
            theirs.append(other.feature_importances_)
        gap = np.mean(ours, axis=0) - np.mean(theirs, axis=0)
        self.assertLess(np.abs(gap).max(), 0.03)
        mine = permutation_importance(other, parts.X_test, parts.y_test, 100, 1)
        reference = sklearn_permutation(
            other, parts.X_test, parts.y_test, n_repeats=100, random_state=1
        )
        np.testing.assert_allclose(mine.mean, reference.importances_mean, atol=0.01)


if __name__ == "__main__":
    unittest.main()
