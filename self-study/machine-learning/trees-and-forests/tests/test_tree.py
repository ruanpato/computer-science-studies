"""Impurity, splits and the tree, on numbers worked out by hand and by their properties."""

import re
import unittest
from math import log2

import numpy as np

from trees.data import pasture, ten_hats
from trees.impurity import CRITERIA, decrease, entropy, error_rate, gini
from trees.render import dot_lines, mermaid_lines, text_lines
from trees.tree import LEAF, DecisionTree, best_split, cuts


class Impurity(unittest.TestCase):
    def test_three_groups_by_hand(self) -> None:
        """Half and half: 1 bit, Gini 1/2, error 1/2. One of six: 0.650 bits, 5/18 and 1/6. A pure group: 0."""
        for counts, bits, g, e in (
            ([5, 5], 1.0, 1 / 2, 1 / 2),
            ([1, 5], log2(6) - 5 / 6 * log2(5), 10 / 36, 1 / 6),
            ([4, 0], 0.0, 0.0, 0.0),
            ([0, 0], 0.0, 0.0, 0.0),
            ([2, 1, 1], 1.5, 5 / 8, 1 / 2),
        ):
            self.assertAlmostEqual(float(entropy(counts)), bits)
            self.assertAlmostEqual(float(gini(counts)), g)
            self.assertAlmostEqual(float(error_rate(counts)), e)

    def test_equal_shares_are_the_most_mixed(self) -> None:
        """K equal classes give log2 K bits and Gini 1 - 1/K, and no random counts give more."""
        rng = np.random.default_rng(1)
        for k in range(2, 8):
            self.assertAlmostEqual(float(entropy(np.ones(k))), log2(k))
            self.assertAlmostEqual(float(gini(np.ones(k))), 1 - 1 / k)
            random = rng.integers(0, 30, (200, k)) + np.eye(k)[0]
            self.assertTrue(np.all(entropy(random) <= log2(k) + 1e-12))
            self.assertTrue(np.all(gini(random) <= 1 - 1 / k + 1e-12))

    def test_gini_is_the_chance_of_two_draws_that_differ(self) -> None:
        """Counted over every ordered pair of 3 ignored, 2 eaten and 1 stolen hats, with replacement."""
        hats = [0, 0, 0, 1, 1, 2]
        pairs = [a != b for a in hats for b in hats]
        self.assertAlmostEqual(float(gini([3, 2, 1])), np.mean(pairs))

    def test_the_first_split_of_the_ten_hats_by_hand(self) -> None:
        """Cheese at most 3 leaves 4 ignored on one side and 1 ignored with 5 eaten on the other: the entropy
        falls from 1 to 0.6 x 0.650 = 0.390, and Gini from 1/2 to 0.6 x 5/18 = 1/6."""
        gain = decrease([5, 5], [4, 0], [1, 5], entropy)
        self.assertAlmostEqual(gain, 1 - 0.6 * (log2(6) - 5 / 6 * log2(5)))
        self.assertAlmostEqual(gain, 0.610, places=3)
        self.assertAlmostEqual(decrease([5, 5], [4, 0], [1, 5], gini), 1 / 3)

    def test_the_error_rate_does_not_see_a_pure_side(self) -> None:
        """From [4, 4], the split [3, 1] | [1, 3] and the split [2, 4] | [2, 0] both make two mistakes, but the
        second has a side that is finished. Entropy and Gini prefer it, and the error rate cannot choose."""
        even, pure = ([3, 1], [1, 3]), ([2, 4], [2, 0])
        self.assertAlmostEqual(
            decrease([4, 4], *even, error_rate), decrease([4, 4], *pure, error_rate)
        )
        self.assertAlmostEqual(decrease([4, 4], *even, gini), 1 / 8)
        self.assertAlmostEqual(decrease([4, 4], *pure, gini), 1 / 6)
        self.assertGreater(
            decrease([4, 4], *pure, entropy), decrease([4, 4], *even, entropy)
        )

    def test_no_split_raises_the_impurity(self) -> None:
        """Both criteria are concave, so over 2000 random splits the decrease is never negative."""
        rng = np.random.default_rng(2)
        for _ in range(2000):
            left, right = rng.integers(0, 12, (2, 3)) + np.eye(3)[:2].astype(int)
            for criterion in CRITERIA.values():
                self.assertGreaterEqual(
                    decrease(left + right, left, right, criterion), -1e-12
                )


def brute_force(X: np.ndarray, y: np.ndarray, criterion, min_leaf: int) -> float:
    """The least weighted impurity of two children, trying every value of every feature as a threshold."""
    best = np.inf
    for column in X.T:
        for threshold in column:
            left = np.bincount(y[column <= threshold], minlength=3)
            right = np.bincount(y[column > threshold], minlength=3)
            if min(left.sum(), right.sum()) >= min_leaf:
                children = (
                    left.sum() * criterion(left) + right.sum() * criterion(right)
                ) / len(y)
                best = min(best, float(children))
    return best


class Splits(unittest.TestCase):
    def test_the_cumulative_counts_find_the_split_of_brute_force(self) -> None:
        """On 200 random groups with repeated values, for both criteria and leaves of 1 to 4 samples."""
        rng = np.random.default_rng(4)
        for _ in range(200):
            n, least = int(rng.integers(2, 25)), int(rng.integers(1, 5))
            X, y = rng.integers(0, 8, (n, 3)).astype(float), rng.integers(0, 3, n)
            for name, criterion in CRITERIA.items():
                found = best_split(X, np.eye(3)[y], name, least)
                expected = brute_force(X, y, criterion, least)
                if found is None:
                    self.assertEqual(expected, np.inf)
                else:
                    self.assertAlmostEqual(found.children, expected, places=10)

    def test_a_threshold_is_the_middle_of_two_values_and_sends_them_apart(self) -> None:
        """Between 3 and 4 it is 3.5. Between two neighbours in floating point there is no middle, and the lower
        one serves, so that the samples on each side are still the ones that were counted."""
        onehot = np.eye(2)
        self.assertEqual(
            best_split(np.array([[3.0], [4.0]]), onehot, "gini").threshold, 3.5
        )
        low = 1.0
        for high in (np.nextafter(1.0, 2.0), np.nextafter(np.nextafter(1.0, 2.0), 2.0)):
            threshold = best_split(np.array([[low], [high]]), onehot, "gini").threshold
            self.assertTrue(low <= threshold < high)

    def test_equal_values_are_not_cut(self) -> None:
        """A constant feature has no cut, and neither has a group of one sample."""
        self.assertIsNone(best_split(np.ones((6, 2)), np.eye(2)[[0, 1] * 3], "gini"))
        self.assertIsNone(best_split(np.ones((1, 2)), np.eye(2)[[0]], "gini"))
        _, children = cuts(
            np.array([[1.0], [1.0], [2.0]]), np.eye(2)[[0, 1, 1]], "gini"
        )
        self.assertEqual(np.isfinite(children).ravel().tolist(), [False, True])

    def test_the_margin_tells_a_tie(self) -> None:
        """The same column twice is a tie, taken by the first one; the ten hats have a clear winner, whose second
        is the cut at 2.5, worse by 0.604 - 0.390 bits."""
        X = np.array([[0.0, 0.0], [1.0, 1.0], [2.0, 2.0]])
        tie = best_split(X, np.eye(2)[[0, 1, 1]], "entropy")
        self.assertEqual((tie.feature, tie.margin), (0, 0.0))
        hats = ten_hats()
        clear = best_split(hats.X, np.eye(2)[hats.y], "entropy")
        self.assertEqual((clear.feature, clear.threshold), (0, 3.5))
        second = 0.7 * float(entropy([2, 5]))
        self.assertAlmostEqual(clear.margin, second - 0.6 * float(entropy([1, 5])))


class Tree(unittest.TestCase):
    def test_the_tree_of_the_ten_hats(self) -> None:
        """By hand: cheese at most 3.5 is ignored; above it, a brim of at most 14.5 cm is eaten and the hat of
        16 cm, which does not fit in the mouth, is ignored. Both criteria grow this tree."""
        hats = ten_hats()
        for criterion in CRITERIA:
            tree = DecisionTree(criterion).fit(hats.X, hats.y)
            self.assertEqual(tree.feature_.tolist(), [0, LEAF, 1, LEAF, LEAF])
            np.testing.assert_allclose(tree.threshold_[[0, 2]], [3.5, 14.5])
            self.assertEqual(
                tree.counts_.tolist(), [[5, 5], [4, 0], [1, 5], [0, 5], [1, 0]]
            )
            self.assertEqual((tree.depth, tree.n_leaves), (2, 3))
            self.assertEqual(
                tree.predict([[2, 8], [6, 9], [6, 20]]).tolist(), [0, 1, 0]
            )

    def test_importance_by_impurity_by_hand(self) -> None:
        """With Gini, the cheese brings 1/2 - 1/6 = 1/3 and the brim 6/10 x 5/18 = 1/6: two thirds and one."""
        hats = ten_hats()
        tree = DecisionTree("gini").fit(hats.X, hats.y)
        np.testing.assert_allclose(tree.feature_importances_, [2 / 3, 1 / 3])

    def test_a_tree_without_limits_memorises(self) -> None:
        """300 hats, 8% of them with a fate that makes no sense: every one is learned by heart."""
        hats = pasture()
        for criterion in CRITERIA:
            tree = DecisionTree(criterion).fit(hats.X, hats.y)
            np.testing.assert_array_equal(tree.predict(hats.X), hats.y)
            leaves = tree.feature_ == LEAF
            np.testing.assert_array_equal(tree.impurity_[leaves], 0.0)

    def test_an_exclusive_or_needs_a_split_that_gains_nothing(self) -> None:
        """Jurema eats a hat that is either old or wet, but not both. No single question lowers the impurity, and
        the tree asks one anyway, because the second one settles everything."""
        X = np.array([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])
        y = np.array([0, 1, 1, 0])
        tree = DecisionTree("entropy").fit(X, y)
        self.assertEqual(tree.impurity_.tolist()[:2], [1.0, 1.0])
        np.testing.assert_array_equal(tree.predict(X), y)
        self.assertEqual(tree.n_nodes, 7)

    def test_the_limits_hold(self) -> None:
        """Over random limits: no path longer than max_depth, no leaf smaller than min_samples_leaf, and no node
        smaller than min_samples_split with children."""
        hats = pasture()
        rng = np.random.default_rng(5)
        for _ in range(40):
            depth, split, leaf = (int(v) for v in rng.integers([1, 2, 1], [9, 60, 40]))
            tree = DecisionTree("gini", depth, split, leaf).fit(hats.X, hats.y)
            sizes = tree.counts_.sum(axis=1)
            leaves = tree.feature_ == LEAF
            self.assertLessEqual(tree.depth, depth)
            self.assertGreaterEqual(sizes[leaves].min(), leaf)
            if not leaves.all():
                self.assertGreaterEqual(sizes[~leaves].min(), split)

    def test_each_node_holds_what_its_children_hold(self) -> None:
        """The counts of two children add up to those of their parent, and the samples that reach a leaf in apply
        are the ones it was grown with."""
        hats = pasture()
        tree = DecisionTree("entropy", 6).fit(hats.X, hats.y)
        inner = tree.feature_ != LEAF
        np.testing.assert_array_equal(
            tree.counts_[inner],
            tree.counts_[tree.left_[inner]] + tree.counts_[tree.right_[inner]],
        )
        reached = tree.apply(hats.X)
        for leaf in np.flatnonzero(~inner):
            np.testing.assert_array_equal(
                np.bincount(hats.y[reached == leaf], minlength=2), tree.counts_[leaf]
            )

    def test_only_the_order_of_the_values_matters(self) -> None:
        """With a feature in other units, or squeezed by a logarithm, the tree makes the same groups: it needs no
        standardiser, unlike the neighbours."""
        hats = pasture()
        tree = DecisionTree("gini", 5).fit(hats.X, hats.y)
        stretched = np.column_stack([1000 * hats.X[:, 0] - 7, np.log(hats.X[:, 1])])
        other = DecisionTree("gini", 5).fit(stretched, hats.y)
        np.testing.assert_array_equal(tree.counts_, other.counts_)
        np.testing.assert_array_equal(tree.apply(hats.X), other.apply(stretched))

    def test_a_group_of_one_class_is_a_leaf(self) -> None:
        """If Jurema ate every hat there is nothing to ask, and no feature matters."""
        tree = DecisionTree().fit(np.arange(6.0).reshape(3, 2), np.array(["eaten"] * 3))
        self.assertEqual((tree.n_nodes, tree.depth), (1, 0))
        self.assertEqual(tree.predict([[9.0, 9.0]]).tolist(), ["eaten"])
        self.assertEqual(tree.feature_importances_.tolist(), [0.0, 0.0])

    def test_random_subsets_go_past_constant_features(self) -> None:
        """With one feature drawn per node and nine constant ones, the tree still finds the one that varies."""
        X = np.zeros((20, 10))
        X[:, 7] = np.arange(20)
        y = (X[:, 7] > 11).astype(int)
        for seed in range(10):
            tree = DecisionTree(max_features=1, seed=seed).fit(X, y)
            self.assertEqual(tree.feature_.tolist(), [7, LEAF, LEAF])

    def test_what_is_refused(self) -> None:
        """Limits that make no sense, an unknown criterion and an empty training set."""
        for options in (
            {"criterion": "intuition"},
            {"max_depth": 0},
            {"min_samples_split": 1},
            {"min_samples_leaf": 0},
            {"max_features": 0},
        ):
            with self.assertRaises(ValueError):
                DecisionTree(**options)
        with self.assertRaisesRegex(ValueError, "at least one"):
            DecisionTree().fit(np.empty((0, 2)), np.empty(0, dtype=int))


class Drawings(unittest.TestCase):
    def setUp(self) -> None:
        hats = ten_hats()
        self.names = hats.feature_names, hats.class_names
        self.tree = DecisionTree("entropy").fit(hats.X, hats.y)

    def test_the_tree_as_text(self) -> None:
        """Five nodes, with their counts and their entropy, the branches drawn with ASCII."""
        self.assertEqual(
            text_lines(self.tree, *self.names),
            [
                "[samples of ignored, of eaten] entropy of the node",
                "smell of cheese <= 3.5?  [5, 5] 1.000",
                "|-- yes: ignored  [4, 0] 0.000",
                "`-- no: brim (cm) <= 14.5?  [1, 5] 0.650",
                "    |-- yes: eaten  [0, 5] 0.000",
                "    `-- no: ignored  [1, 0] 0.000",
            ],
        )

    def test_the_graphviz_file_has_a_node_per_node_and_an_edge_per_answer(self) -> None:
        """Five nodes, four edges, braces that close, and quotes in a name that do not end the label."""
        names = ['smell of "cheese"', "brim"]
        lines = dot_lines(self.tree, names, self.names[1])
        self.assertEqual(lines[0], "digraph tree {")
        self.assertEqual(lines[-1], "}")
        nodes = [line for line in lines if re.match(r"    n\d+ \[", line)]
        edges = [line for line in lines if "->" in line]
        self.assertEqual((len(nodes), len(edges)), (5, 4))
        self.assertIn('smell of \\"cheese\\" <= 3.5?', nodes[0])
        for line in nodes + edges:
            self.assertEqual(len(re.findall(r'(?<!\\)"', line)) % 2, 0)

    def test_the_mermaid_diagram_escapes_what_mermaid_reads(self) -> None:
        """The same five nodes and four edges, with < written as an entity."""
        lines = mermaid_lines(self.tree, *self.names)
        self.assertEqual(lines[0], "flowchart TB")
        self.assertEqual(len(lines), 10)
        self.assertIn('n0["smell of cheese #lt;= 3.5?<br>5, 5"]', lines[1])
        self.assertIn("    n0 -->|yes| n1", lines)


if __name__ == "__main__":
    unittest.main()
