"""The random forest, its out-of-bag samples and the two importances."""

import unittest

import numpy as np

from trees.data import pasture, pasture_grid, reached, wardrobe
from trees.experiments import importances, likeness
from trees.forest import RandomForest
from trees.importance import permutation_importance
from trees.tree import DecisionTree


class Forest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.hats = pasture()
        cls.forest = RandomForest(60, seed=4).fit(cls.hats.X, cls.hats.y)

    def test_the_same_seed_gives_the_same_forest(self) -> None:
        """And a larger forest begins with the trees of the smaller one."""
        larger = RandomForest(80, seed=4).fit(self.hats.X, self.hats.y)
        for a, b in zip(self.forest.trees_, larger.trees_, strict=False):
            np.testing.assert_array_equal(a.feature_, b.feature_)
            np.testing.assert_array_equal(a.threshold_, b.threshold_)
        other = RandomForest(1, seed=5).fit(self.hats.X, self.hats.y)
        self.assertNotEqual(
            other.trees_[0].threshold_[0], self.forest.trees_[0].threshold_[0]
        )

    def test_a_third_of_the_samples_stays_out_of_each_bag(self) -> None:
        """The chance of a sample being missed by n draws is (1 - 1/n)^n, 0.367 for 300 hats. The mean of 60
        trees is within four standard errors of it."""
        share = self.forest.out_of_bag_.mean(axis=1)
        expected = (1 - 1 / 300) ** 300
        self.assertLess(
            abs(share.mean() - expected), 4 * share.std(ddof=1) / np.sqrt(60)
        )

    def test_the_forest_is_the_mean_of_its_trees(self) -> None:
        """The probabilities are the average of those of the trees, and so are the staged ones at the end."""
        X = pasture_grid(20, 20)
        mean = np.mean([tree.predict_proba(X) for tree in self.forest.trees_], axis=0)
        np.testing.assert_allclose(self.forest.predict_proba(X), mean)
        stages = list(self.forest.staged_proba(X))
        self.assertEqual(len(stages), 60)
        np.testing.assert_allclose(stages[-1], mean)
        np.testing.assert_allclose(stages[0], self.forest.trees_[0].predict_proba(X))

    def test_the_out_of_bag_vote_of_one_hat_by_hand(self) -> None:
        """For the first hat, the mean of the trees whose bag does not hold it, and of no other."""
        votes = [
            tree.predict_proba(self.hats.X[:1])[0]
            for tree, out in zip(
                self.forest.trees_, self.forest.out_of_bag_, strict=True
            )
            if out[0]
        ]
        self.assertTrue(0 < len(votes) < 60)
        np.testing.assert_allclose(
            list(self.forest.staged_oob())[-1][0], np.mean(votes, axis=0)
        )

    def test_out_of_bag_is_the_error_on_new_hats_and_training_is_not(self) -> None:
        """On 20,000 new hats the forest errs like its out-of-bag estimate, to within 5 points, while on its
        training hats it makes almost no mistakes."""
        new = pasture(20_000, 99)
        error = np.mean(self.forest.predict(new.X) != new.y)
        training = np.mean(self.forest.predict(self.hats.X) != self.hats.y)
        self.assertLess(abs(self.forest.oob_error_ - error), 0.05)
        self.assertLess(training, 0.01)
        self.assertGreater(error, 0.08)

    def test_many_trees_beat_one(self) -> None:
        """Over ten pastures of 200 hats, the forest agrees with the rope on more of the area than a tree without
        limits in every one of them."""
        grid = pasture_grid(40, 40)
        truth = reached(grid)
        for seed in range(10):
            hats = pasture(200, seed)
            tree = DecisionTree().fit(hats.X, hats.y)
            forest = RandomForest(50, seed=seed).fit(hats.X, hats.y)
            self.assertGreater(
                np.mean(forest.predict(grid) == truth),
                np.mean(tree.predict(grid) == truth),
            )

    def test_without_chance_the_forest_is_one_tree(self) -> None:
        """No bootstrap and all the features: every tree is the decision tree, and nothing is out of the bag."""
        forest = RandomForest(3, max_features=None, bootstrap=False).fit(
            self.hats.X, self.hats.y
        )
        tree = DecisionTree().fit(self.hats.X, self.hats.y)
        for other in forest.trees_:
            np.testing.assert_array_equal(tree.threshold_, other.threshold_)
        with self.assertRaisesRegex(ValueError, "out of its bag"):
            forest.staged_oob_error()

    def test_a_class_that_a_bag_misses_is_not_lost(self) -> None:
        """With one stolen hat among 40, many bags miss it, and every tree still answers for three classes."""
        rng = np.random.default_rng(1)
        X, y = rng.normal(size=(40, 2)), np.array([0] * 20 + [1] * 19 + [2])
        forest = RandomForest(30).fit(X, y)
        self.assertTrue(forest.out_of_bag_[:, -1].any())
        self.assertEqual(forest.predict_proba(X).shape, (40, 3))

    def test_likeness_by_hand(self) -> None:
        """Three trees on two hats: all agree on the first, and one pair of three on the second, so 2/3."""
        says = np.array([[1, 0], [1, 0], [1, 1]])
        self.assertAlmostEqual(likeness(says), (1 + 1 / 3) / 2)

    def test_what_is_refused(self) -> None:
        """A forest without trees, and a name of max_features that is not known."""
        with self.assertRaises(ValueError):
            RandomForest(0)
        with self.assertRaises(ValueError):
            RandomForest(max_features="a few")


class ReadsTheFirst:
    """A model that answers by the sign of the first feature."""

    def predict(self, X: np.ndarray) -> np.ndarray:
        return (X[:, 0] > 0).astype(int)


class Importance(unittest.TestCase):
    def test_a_feature_that_is_not_read_has_no_importance(self) -> None:
        """Shuffling it changes no answer, so the drop is exactly 0 in every shuffle."""
        rng = np.random.default_rng(1)
        X = rng.normal(size=(100, 3))
        found = permutation_importance(ReadsTheFirst(), X, (X[:, 0] > 0).astype(int))
        self.assertEqual(found.score, 1.0)
        np.testing.assert_array_equal(found.drops[1:], 0.0)

    def test_the_mean_drop_is_the_one_over_all_exchanges(self) -> None:
        """In a random shuffle each sample receives the value of any sample with the same chance, so the expected
        score is the mean over all pairs. 400 shuffles come within four standard errors of it."""
        rng = np.random.default_rng(2)
        X = rng.normal(0.3, 1.0, (60, 2))
        y = (X[:, 0] + rng.normal(0, 0.5, 60) > 0).astype(int)
        says = X[:, 0] > 0
        expected = np.mean(says == y) - np.mean(says[:, np.newaxis] == y)
        found = permutation_importance(ReadsTheFirst(), X, y, repeats=400, seed=3)
        error = found.drops[0].std(ddof=1) / 20
        self.assertLess(abs(found.mean[0] - expected), 4 * error)

    def test_the_data_is_given_back_as_it_was(self) -> None:
        """The columns are shuffled in a copy."""
        X = np.random.default_rng(3).normal(size=(20, 2))
        before = X.copy()
        permutation_importance(ReadsTheFirst(), X, np.zeros(20, dtype=int), 2)
        np.testing.assert_array_equal(X, before)

    def test_impurity_pays_for_the_serial_number_and_permutation_does_not(self) -> None:
        """Over five wardrobes, the price and the serial number, which say nothing, have more importance by
        impurity than 3% each; the ribbon, useless too but with two values, has less than half of theirs. On the
        test part, the permutation gives each of the three less than a point and a half of accuracy."""
        impurity, permuted = [], []
        for seed in range(5):
            found = importances(wardrobe(400, seed), 60, 10, seed)
            impurity.append(found.impurity[3:])
            permuted.append(found.test.mean[3:])
        price, serial, ribbon = np.mean(impurity, axis=0)
        self.assertGreater(min(price, serial), 0.03)
        self.assertLess(ribbon, min(price, serial) / 2)
        self.assertLess(np.abs(np.mean(permuted, axis=0)).max(), 0.015)

    def test_at_least_one_shuffle(self) -> None:
        """Zero shuffles measure nothing and are refused."""
        with self.assertRaises(ValueError):
            permutation_importance(ReadsTheFirst(), np.ones((2, 1)), np.ones(2), 0)


if __name__ == "__main__":
    unittest.main()
