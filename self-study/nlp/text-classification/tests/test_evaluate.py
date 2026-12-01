"""Splits, scores, the baseline and the experiments, on the sample reviews and on labels written by hand."""

import unittest

import numpy as np
from sklearn import metrics

from textclass.data import read_tsv
from textclass.evaluate import (
    baseline_cross_validate,
    compare_implementations,
    cross_validate,
    domain_transfer,
    evaluation_table,
    folds,
    holdout_indices,
    majority,
    score,
    texts_and_labels,
)
from textclass.models import Settings

DOCUMENTS = read_tsv()
_, LABELS = texts_and_labels(DOCUMENTS)


class Splits(unittest.TestCase):
    def test_the_folds_cover_every_text_once_with_balanced_classes(self) -> None:
        parts = folds(LABELS, 5, 74)
        together = np.sort(np.concatenate(parts))
        np.testing.assert_array_equal(together, np.arange(len(LABELS)))
        for part in parts:
            self.assertEqual(
                np.sum(LABELS[part] == "positive"), np.sum(LABELS[part] == "negative")
            )

    def test_the_same_seed_cuts_the_same_way_and_another_does_not(self) -> None:
        a, b = holdout_indices(LABELS, 74), holdout_indices(LABELS, 74)
        np.testing.assert_array_equal(a[1], b[1])
        self.assertFalse(np.array_equal(a[1], holdout_indices(LABELS, 75)[1]))
        self.assertEqual(len(a[1]), 24)

    def test_one_fold_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            folds(LABELS, 1, 74)


class Scores(unittest.TestCase):
    def test_hand_computed_scores_of_a_small_confusion_matrix(self) -> None:
        # True positive 3, false negative 1, false positive 2, true negative 4.
        y_true = ["p"] * 4 + ["n"] * 6
        y_pred = ["p", "p", "p", "n", "p", "p", "n", "n", "n", "n"]
        s = score(y_true, y_pred, ["n", "p"])
        self.assertEqual(s.matrix.tolist(), [[4, 2], [1, 3]])
        self.assertAlmostEqual(s.accuracy, 0.7)
        # n: P 4/5, R 4/6; p: P 3/5, R 3/4.
        self.assertAlmostEqual(s.precision, (4 / 5 + 3 / 5) / 2)
        self.assertAlmostEqual(s.recall, (4 / 6 + 3 / 4) / 2)
        f1_n, f1_p = 2 * 4 / (5 + 6), 2 * 3 / (5 + 4)
        self.assertAlmostEqual(s.f1, (f1_n + f1_p) / 2)
        self.assertAlmostEqual(s.f1, metrics.f1_score(y_true, y_pred, average="macro"))

    def test_the_majority_class_breaks_ties_alphabetically(self) -> None:
        self.assertEqual(majority(np.array(["b", "a", "b"])), "b")
        self.assertEqual(majority(np.array(["b", "a"])), "a")


class Experiments(unittest.TestCase):
    def test_every_model_beats_the_majority_baseline(self) -> None:
        rows = evaluation_table(DOCUMENTS, Settings(), 74, 5)
        self.assertEqual(rows[0].name, "majority class")
        self.assertAlmostEqual(rows[0].cv_accuracy[0], 0.5)
        for row in rows[1:]:
            with self.subTest(model=row.name):
                self.assertGreater(row.holdout.accuracy, 0.7)
                self.assertGreater(row.cv_accuracy[0], 0.8)

    def test_cross_validation_predicts_every_text_once(self) -> None:
        results, predicted = cross_validate(DOCUMENTS, Settings(model="nb"), 4, 74)
        self.assertEqual(len(results), 4)
        self.assertTrue(all(p in ("positive", "negative") for p in predicted))
        mean = np.mean([r.accuracy for r in results])
        self.assertAlmostEqual(mean, np.mean(predicted == LABELS), places=12)
        self.assertEqual(len(baseline_cross_validate(DOCUMENTS, 4, 74)), 4)

    def test_both_implementations_agree_on_every_label(self) -> None:
        for row in compare_implementations(DOCUMENTS, Settings(), 74):
            with self.subTest(model=row.name):
                self.assertEqual(row.same_predictions, 1.0)
                self.assertLess(row.largest_probability_gap, 1e-4)
                self.assertEqual(row.scratch.accuracy, row.sklearn.accuracy)

    def test_domain_transfer_tests_each_source_on_its_own_texts(self) -> None:
        rows = domain_transfer(DOCUMENTS, Settings(model="nb"), 74, 4)
        self.assertEqual([r.source for r in rows], ["cinema", "padaria", "pousada"])
        self.assertTrue(all(r.size == 40 for r in rows))
        self.assertTrue(all(r.across.accuracy > 0.5 for r in rows))


if __name__ == "__main__":
    unittest.main()
