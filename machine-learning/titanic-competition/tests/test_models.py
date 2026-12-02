"""The models and the cross-validation on the invented voyage of the Gravy Boat: every pipeline works from the
raw columns, the folds are stratified, everything learned is learned inside the training folds, and the
same seed gives the same scores."""

import unittest

import numpy as np
from sklearn.model_selection import cross_validate

from titanic import evaluate, synthetic
from titanic.data import load_sample, outcomes
from titanic.features import as_matrix
from titanic.models import MODELS, GroupMajority, build

VOYAGE = synthetic.voyage(300, 60, seed=7)
X = as_matrix(VOYAGE.train)
Y = np.asarray(outcomes(VOYAGE.train))


class GroupMajorityTest(unittest.TestCase):
    def test_the_women_survive_when_the_training_rows_say_so(self):
        sample = load_sample()
        rule = GroupMajority("sex").fit(as_matrix(sample), outcomes(sample))
        self.assertEqual(rule.rule_, {"female": 1, "male": 0})
        np.testing.assert_array_equal(
            rule.predict(as_matrix(sample)), [int(p.sex == "female") for p in sample]
        )

    def test_a_value_not_seen_in_fit_gets_the_overall_majority(self):
        sample = load_sample()
        rule = GroupMajority("embarked").fit(as_matrix(sample), outcomes(sample))
        row = as_matrix(sample[:1])
        row[0, 9] = "Atlantis"
        self.assertEqual(rule.predict(row)[0], 1)  # 9 of the 16 survived


class PipelinesTest(unittest.TestCase):
    def test_every_model_fits_the_raw_columns_and_predicts_0_or_1(self):
        test = as_matrix(VOYAGE.test)
        for name in MODELS:
            predictions = build(name).fit(X, Y).predict(test)
            self.assertEqual(len(predictions), len(VOYAGE.test), name)
            self.assertTrue(set(np.unique(predictions)) <= {0, 1}, name)

    def test_an_unknown_model_is_named(self):
        with self.assertRaisesRegex(KeyError, "no model 'oracle'"):
            build("oracle")

    def test_the_models_learn_the_invented_rule(self):
        scores = {
            s.name: s.mean
            for s in evaluate.compare(
                X, Y, ("majority", "logistic", "boosting"), repeats=1
            )
        }
        self.assertGreaterEqual(scores["logistic"], scores["majority"] + 0.1)
        self.assertGreaterEqual(scores["boosting"], scores["majority"] + 0.1)


class CrossValidationTest(unittest.TestCase):
    def test_folds_are_stratified(self):
        share = Y.mean()
        for _, test in evaluate.splitter(5, 2).split(X, Y):
            self.assertLessEqual(abs(Y[test].sum() - share * len(test)), 1.0)

    def test_the_same_seed_gives_the_same_scores(self):
        first = evaluate.score(X, Y, "forest", repeats=2, seed=11)
        again = evaluate.score(X, Y, "forest", repeats=2, seed=11)
        other = evaluate.score(X, Y, "forest", repeats=2, seed=12)
        np.testing.assert_array_equal(first.test, again.test)
        self.assertFalse(np.array_equal(first.test, other.test))

    def test_empty_fields_are_filled_by_what_each_training_fold_learned(self):
        result = cross_validate(
            build("logistic"), X, Y, cv=evaluate.splitter(5, 1), return_estimator=True
        )
        whole = build("logistic").fit(X, Y).named_steps["features"].age_by_title_
        per_fold = [
            e.named_steps["features"].age_by_title_ for e in result["estimator"]
        ]
        self.assertTrue(any(fold != whole for fold in per_fold))
        self.assertEqual(len({tuple(sorted(f.items())) for f in per_fold}), 5)


class StudiesTest(unittest.TestCase):
    def test_ablation_names_each_feature_set(self):
        names = [s.name for s in evaluate.ablation(X, Y, "logistic", repeats=1)]
        self.assertEqual(names[:2], ["basic", "engineered"])
        self.assertIn("without title", names)

    def test_a_search_with_a_budget_and_its_nested_estimate(self):
        result = evaluate.search(X, Y, "logistic", budget=3, folds=3)
        self.assertEqual(set(result.best_params), {"C"})
        self.assertEqual(len(result.nested), 3)
        again = evaluate.search(X, Y, "logistic", budget=3, folds=3)
        self.assertEqual(result.best_params, again.best_params)

    def test_the_learning_curve_grows(self):
        c = evaluate.curve(X, Y, "logistic", points=4)
        self.assertTrue(np.all(np.diff(c.sizes) > 0))
        self.assertEqual(c.sizes[-1], 240)  # four fifths of 300

    def test_a_column_the_pipeline_does_not_read_is_not_important(self):
        rows = {c: m for c, m, _ in evaluate.importance(X, Y, "logistic", shuffles=2)}
        self.assertEqual(rows["ticket"], 0.0)
        self.assertGreater(rows["sex"] + rows["name"], 0.05)

    def test_out_of_fold_errors_add_up(self):
        e = evaluate.errors(X, Y, "logistic")
        self.assertEqual(int(e.confusion.sum()), 300)
        self.assertEqual(sum(n for _, n, _, _ in e.groups["title"]), 300)
        self.assertAlmostEqual(e.accuracy, float((e.predicted == Y).mean()))


if __name__ == "__main__":
    unittest.main()
