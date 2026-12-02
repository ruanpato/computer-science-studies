"""The comparison with scikit-learn on the same data."""

import unittest

import numpy as np
from sklearn import feature_selection, model_selection
from sklearn.linear_model import LogisticRegression

from validation.folds import KFold, StratifiedKFold
from validation.pipeline import SelectBest
from validation.reference import compare, fold_numbers


class AgainstScikitLearn(unittest.TestCase):
    def test_folds_without_shuffling_are_the_same_index_by_index(self) -> None:
        """Over 100 random label vectors, KFold and StratifiedKFold send each sample to the same fold as
        scikit-learn's."""
        rng = np.random.default_rng(3)
        for _ in range(100):
            k = int(rng.integers(2, 9))
            totals = rng.integers(k, 40, int(rng.integers(2, 5)))
            y = rng.permutation(np.repeat(np.arange(len(totals)), totals))
            X = np.zeros((len(y), 1))
            for ours, theirs in (
                (KFold(k), model_selection.KFold(k)),
                (StratifiedKFold(k), model_selection.StratifiedKFold(k)),
            ):
                np.testing.assert_array_equal(
                    fold_numbers(ours, X, y), fold_numbers(theirs, X, y)
                )

    def test_shuffled_stratified_folds_have_the_same_counts(self) -> None:
        """The shuffles differ, since the generators do, but each fold gets as many samples of each class."""
        y = np.random.default_rng(1).permutation(np.repeat([0, 1, 2], [31, 17, 9]))
        X = np.zeros((len(y), 1))
        ours = fold_numbers(StratifiedKFold(4, 5), X, y)
        theirs = fold_numbers(
            model_selection.StratifiedKFold(4, shuffle=True, random_state=5), X, y
        )
        for label in range(3):
            np.testing.assert_array_equal(
                np.bincount(ours[y == label]), np.bincount(theirs[y == label])
            )

    def test_select_best_keeps_the_columns_of_select_k_best(self) -> None:
        """The order by |r| is the order by the F statistic of f_classif and of f_regression."""
        rng = np.random.default_rng(2)
        X = rng.normal(size=(80, 30))
        classes = (X[:, 3] + rng.normal(size=80) > 0).astype(int)
        numbers = X[:, 5] - X[:, 8] + rng.normal(size=80)
        for y, statistic in (
            (classes, feature_selection.f_classif),
            (numbers, feature_selection.f_regression),
        ):
            theirs = feature_selection.SelectKBest(statistic, k=7).fit(X, y)
            self.assertEqual(
                SelectBest(7).fit(X, y).kept_.tolist(),
                theirs.get_support(indices=True).tolist(),
            )

    def test_scores_curves_and_the_nested_search_are_the_same(self) -> None:
        """The seven comparisons of `compare`, on the case study's development part, the rooster and the
        bakery, agree to better than 1e-6."""
        rows = compare()
        self.assertEqual(len(rows), 7)
        for row in rows:
            self.assertLess(row.gap, 1e-6, row)

    def test_scikit_learn_takes_the_folds_of_this_work(self) -> None:
        """A splitter of this work is a valid cv for cross_val_score, which then returns one score per fold."""
        X = np.random.default_rng(0).normal(size=(60, 2))
        y = (X[:, 0] > 0).astype(int)
        scores = model_selection.cross_val_score(
            LogisticRegression(), X, y, cv=StratifiedKFold(6, 1)
        )
        self.assertEqual(len(scores), 6)


if __name__ == "__main__":
    unittest.main()
