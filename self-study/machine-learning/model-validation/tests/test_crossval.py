"""Cross-validation, pipelines, searches, nested cross-validation and curves, on cases worked out by hand."""

import unittest
from typing import ClassVar

import numpy as np

from validation.crossval import (
    ACCURACY,
    MSE,
    Candidate,
    cross_validate,
    learning_curve,
    nested,
    out_of_fold,
    search,
    validation_curve,
)
from validation.folds import KFold, RepeatedFolds, StratifiedKFold
from validation.models import Majority, Polynomial
from validation.pipeline import Pipeline, SelectBest, Standardise, correlations


class Constant:
    """Predicts a fixed number, whatever it is fitted on."""

    def __init__(self, value: float) -> None:
        self.value = value

    def fit(self, X, y) -> "Constant":
        return self

    def predict(self, X) -> np.ndarray:
        return np.full(len(X), self.value)


class Spy(Constant):
    """Writes down the samples each fit receives; X holds the number of each sample."""

    log: ClassVar[list[list[int]]] = []

    def fit(self, X, y) -> "Spy":
        self.log.append(sorted(int(v) for v in X[:, 0]))
        return self


class CrossValidation(unittest.TestCase):
    def test_the_mean_model_by_hand(self) -> None:
        """Targets 0 2 4 6 in two folds: each half is predicted by the mean of the other."""
        y = np.array([0.0, 2.0, 4.0, 6.0])
        scores = cross_validate(
            lambda: Polynomial(0), np.zeros((4, 1)), y, KFold(2), MSE
        )
        # Fold 1 holds 0 and 2, predicted as 5: (25 + 9) / 2. Fold 2 holds 4 and 6, predicted as 1: the same.
        self.assertEqual(scores.validation.tolist(), [17.0, 17.0])
        self.assertEqual(scores.train.tolist(), [1.0, 1.0])
        self.assertEqual((scores.mean, scores.spread), (17.0, 0.0))

    def test_no_fit_ever_sees_its_validation_fold(self) -> None:
        """Each of the five fits receives exactly the samples outside its fold."""
        X = np.arange(20)[:, np.newaxis]
        Spy.log = []
        folds = KFold(5, 3)
        cross_validate(lambda: Spy(0), X, np.zeros(20), folds, MSE)
        self.assertEqual(Spy.log, [train.tolist() for train, _ in folds.split(X)])

    def test_out_of_fold_predictions_average_to_the_score(self) -> None:
        """With folds of equal size, the mean over the samples is the mean over the folds."""
        rng = np.random.default_rng(1)
        x, y = rng.uniform(-1, 1, (30, 1)), rng.normal(size=30)
        folds = KFold(5, 1)
        predictions = out_of_fold(lambda: Polynomial(2), x, y, folds)
        scores = cross_validate(lambda: Polynomial(2), x, y, folds, MSE)
        self.assertAlmostEqual(MSE(y, predictions), scores.mean)
        with self.assertRaisesRegex(ValueError, "exactly one validation fold"):
            out_of_fold(lambda: Polynomial(2), x, y, RepeatedFolds(folds, 2))

    def test_a_search_takes_the_best_mean_and_the_first_of_a_tie(self) -> None:
        """Constants 5, 1, 1 and 3 against a target of 1: the second wins, not its equal."""
        options = [
            Candidate(str(i), lambda v=v: Constant(v))
            for i, v in enumerate((5, 1, 1, 3))
        ]
        X, y = np.zeros((8, 1)), np.ones(8)
        self.assertEqual(search(options, X, y, KFold(2), MSE).winner.name, "1")
        self.assertEqual(search(options, X, y, KFold(2), ACCURACY).winner.name, "1")
        with self.assertRaisesRegex(ValueError, "at least one candidate"):
            search([], X, y, KFold(2), MSE)

    def test_nested_estimate_reads_the_outer_table_where_the_inner_one_points(
        self,
    ) -> None:
        """Targets 0 0 0 1 1 1 in their order, two outer folds and the constants 0 and 1: each outer training
        part holds one class only, so the inner search always picks the constant that fails outside."""
        options = [Candidate(str(v), lambda v=v: Constant(v), f"f{v}") for v in (0, 1)]
        X, y = np.zeros((6, 1)), np.array([0, 0, 0, 1, 1, 1])
        table = nested(options, X, y, KFold(2), KFold(3), ACCURACY)
        everything = table.estimate()
        self.assertEqual([c.name for c in everything.chosen], ["1", "0"])
        self.assertEqual(everything.inner.tolist(), [1.0, 1.0])
        self.assertEqual(everything.outer.tolist(), [0.0, 0.0])
        self.assertEqual(everything.optimism, 1.0)
        self.assertEqual(table.estimate("f0").outer.tolist(), [1.0, 0.0])
        with self.assertRaisesRegex(ValueError, "no candidate"):
            table.estimate("f2")

    def test_the_inner_search_never_sees_the_outer_fold(self) -> None:
        """Every fit of the nested run is inside one outer training part, and the search does 3 fits there
        before the candidate is fitted on all of it."""
        X, y = np.arange(12)[:, np.newaxis], np.zeros(12)
        Spy.log = []
        outer = KFold(4, 2)
        nested([Candidate("spy", lambda: Spy(0))], X, y, outer, KFold(3, 1), MSE)
        for i, (train, _) in enumerate(outer.split(X)):
            block = Spy.log[4 * i : 4 * i + 4]
            self.assertTrue(all(set(fit) < set(train) for fit in block[:3]))
            self.assertEqual(block[3], train.tolist())

    def test_a_learning_curve_grows_by_adding_samples(self) -> None:
        """The samples of a size are kept by the next one, and the largest size is the training part."""
        X, y = np.arange(20)[:, np.newaxis], np.zeros(20)
        Spy.log = []
        folds = KFold(4, 1)
        curve = learning_curve(lambda: Spy(0), X, y, [5, 10, 15], folds, MSE, seed=7)
        self.assertEqual(curve.validation.shape, (3, 4))
        for j, (train, _) in enumerate(folds.split(X)):
            small, middle, whole = (set(part) for part in Spy.log[3 * j : 3 * j + 3])
            self.assertTrue(small < middle < whole)
            self.assertEqual(whole, set(train.tolist()))
        with self.assertRaisesRegex(ValueError, "from 1 to 15"):
            learning_curve(lambda: Spy(0), X, y, [16], folds, MSE)

    def test_a_validation_curve_is_a_cross_validation_per_value(self) -> None:
        """Each row of the curve equals cross_validate with that value on the same folds; the training error
        of nested polynomials never rises with the degree."""
        rng = np.random.default_rng(2)
        x, y = rng.uniform(-1, 1, (40, 1)), rng.normal(size=40)
        folds = KFold(5, 3)
        curve = validation_curve(Polynomial, [1, 2, 3], x, y, folds, MSE)
        for i, degree in enumerate(curve.values):
            scores = cross_validate(lambda d=degree: Polynomial(d), x, y, folds, MSE)
            np.testing.assert_array_equal(curve.validation[i], scores.validation)
        self.assertTrue(np.all(np.diff(curve.train, axis=0) <= 1e-12))


class Pipelines(unittest.TestCase):
    def test_every_step_learns_from_the_training_part_only(self) -> None:
        """Fitted on 0 and 2 (mean 1, deviation 1), the pipeline sends 5 to the model as 4, whatever else it
        is asked to transform."""
        chain = Pipeline(Standardise(), Majority()).fit(
            np.array([[0.0], [2.0]]), np.array([1, 1])
        )
        self.assertEqual(
            chain.transform(np.array([[5.0], [1.0]])).ravel().tolist(), [4.0, 0.0]
        )

    def test_select_best_keeps_the_most_correlated_columns_in_their_order(self) -> None:
        """Columns: minus the target, a constant, noise, the target with a little noise."""
        rng = np.random.default_rng(4)
        y = np.repeat([0, 1], 20)
        X = np.column_stack(
            [-y, np.ones(40), rng.normal(size=40), y + 0.2 * rng.normal(size=40)]
        )
        r = correlations(X, y)
        self.assertAlmostEqual(r[0], -1.0)
        self.assertEqual(r[1], 0.0)
        self.assertEqual(SelectBest(2).fit(X, y).kept_.tolist(), [0, 3])
        with self.assertRaisesRegex(ValueError, "from 1 to 4"):
            SelectBest(5).fit(X, y)

    def test_the_majority_class_scores_the_share_of_the_largest_class(self) -> None:
        """30 of one class and 10 of another, stratified: 0.75 in each of the five folds."""
        y = np.repeat([1, 0], [30, 10])
        scores = cross_validate(
            Majority, np.zeros((40, 1)), y, StratifiedKFold(5, 1), ACCURACY
        )
        self.assertEqual(scores.validation.tolist(), [0.75] * 5)

    def test_models_refuse_what_they_cannot_fit(self) -> None:
        """A negative degree, and more coefficients than samples without a penalty."""
        with self.assertRaisesRegex(ValueError, "0 or more"):
            Polynomial(-1)
        with self.assertRaisesRegex(ValueError, "at least 4 samples"):
            Polynomial(3).fit(np.zeros((3, 1)), np.zeros(3))


if __name__ == "__main__":
    unittest.main()
