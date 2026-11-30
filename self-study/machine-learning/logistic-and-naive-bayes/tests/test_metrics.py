"""The metrics against confusion matrices and ROC curves worked out by hand."""

import unittest
from fractions import Fraction as F

import numpy as np

from classifiers.metrics import (
    accuracy,
    auc,
    brier_score,
    class_scores,
    confusion_matrix,
    log_loss,
    micro_f1,
    rank_auc,
    reliability,
    roc_auc,
    roc_curve,
)

# Three classes. Rows are the true class, columns the predicted one:
#        0  1  2
#   0  [ 1  2  0 ]   precision = TP / column sum = 1/2, 1/3, 3/4
#   1  [ 0  1  1 ]   recall    = TP / row sum    = 1/3, 1/2, 3/4
#   2  [ 1  0  3 ]   F1 = 2 TP / (row + column)  = 2/5, 2/5, 3/4
Y_TRUE = [0, 0, 0, 1, 1, 2, 2, 2, 2]
Y_PRED = [0, 1, 1, 1, 2, 2, 2, 0, 2]


def floats(*fractions: F) -> list[float]:
    return [float(f) for f in fractions]


class ConfusionMatrix(unittest.TestCase):
    def test_counts_of_a_three_class_example(self) -> None:
        matrix, labels = confusion_matrix(Y_TRUE, Y_PRED)
        np.testing.assert_array_equal(matrix, [[1, 2, 0], [0, 1, 1], [1, 0, 3]])
        np.testing.assert_array_equal(labels, [0, 1, 2])

    def test_labels_fix_the_order_and_keep_classes_never_seen(self) -> None:
        matrix, _ = confusion_matrix(
            ["cat", "pie"], ["cat", "cat"], labels=["pie", "cat", "drums"]
        )
        np.testing.assert_array_equal(matrix, [[0, 1, 0], [0, 1, 0], [0, 0, 0]])

    def test_precision_recall_and_f1_by_hand(self) -> None:
        scores = class_scores(*confusion_matrix(Y_TRUE, Y_PRED))
        np.testing.assert_allclose(scores.precision, floats(F(1, 2), F(1, 3), F(3, 4)))
        np.testing.assert_allclose(scores.recall, floats(F(1, 3), F(1, 2), F(3, 4)))
        np.testing.assert_allclose(scores.f1, floats(F(2, 5), F(2, 5), F(3, 4)))
        np.testing.assert_array_equal(scores.support, [3, 2, 4])

    def test_macro_and_weighted_averages(self) -> None:
        scores = class_scores(*confusion_matrix(Y_TRUE, Y_PRED))
        self.assertAlmostEqual(
            scores.average("macro")[2], float((F(2, 5) + F(2, 5) + F(3, 4)) / 3)
        )
        weighted_f1 = (3 * F(2, 5) + 2 * F(2, 5) + 4 * F(3, 4)) / 9
        self.assertAlmostEqual(scores.average("weighted")[2], float(weighted_f1))

    def test_micro_f1_is_the_accuracy(self) -> None:
        matrix, _ = confusion_matrix(Y_TRUE, Y_PRED)
        self.assertAlmostEqual(micro_f1(matrix), 5 / 9)
        self.assertAlmostEqual(accuracy(Y_TRUE, Y_PRED), 5 / 9)

    def test_a_class_never_predicted_has_precision_zero_not_a_division_error(
        self,
    ) -> None:
        scores = class_scores(*confusion_matrix([0, 1, 1], [0, 0, 0]))
        np.testing.assert_allclose(scores.precision, [1 / 3, 0.0])
        np.testing.assert_allclose(scores.f1, [0.5, 0.0])


class Roc(unittest.TestCase):
    # Positives score 0.9, 0.5, 0.3 and negatives 0.9, 0.3: two ties between the classes.
    Y = np.array([1, 0, 1, 0, 1])
    S = np.array([0.9, 0.9, 0.5, 0.3, 0.3])

    def test_tied_scores_enter_together(self) -> None:
        fpr, tpr, thresholds = roc_curve(self.Y, self.S)
        np.testing.assert_allclose(fpr, [0, 0.5, 0.5, 1])
        np.testing.assert_allclose(tpr, [0, 1 / 3, 2 / 3, 1])
        np.testing.assert_array_equal(thresholds, [np.inf, 0.9, 0.5, 0.3])

    def test_the_area_by_trapezoids_equals_the_rank_probability(self) -> None:
        self.assertAlmostEqual(roc_auc(self.Y, self.S), 0.5)
        self.assertAlmostEqual(rank_auc(self.Y, self.S), 0.5)
        rng = np.random.default_rng(5)
        y = rng.integers(0, 2, 200)
        s = np.round(
            rng.random(200) + 0.3 * y, 1
        )  # rounded, so that there are many ties
        self.assertAlmostEqual(roc_auc(y, s), rank_auc(y, s))

    def test_perfect_reversed_and_constant_scores(self) -> None:
        y = np.array([0, 0, 1, 1])
        self.assertEqual(roc_auc(y, [0.1, 0.2, 0.8, 0.9]), 1.0)
        self.assertEqual(roc_auc(y, [0.9, 0.8, 0.2, 0.1]), 0.0)
        self.assertEqual(roc_auc(y, [0.5, 0.5, 0.5, 0.5]), 0.5)

    def test_a_single_class_has_no_curve(self) -> None:
        with self.assertRaises(ValueError):
            roc_curve([1, 1, 1], [0.2, 0.4, 0.6])

    def test_auc_of_a_unit_triangle(self) -> None:
        self.assertEqual(auc(np.array([0.0, 1.0]), np.array([0.0, 1.0])), 0.5)


class ProbabilityScores(unittest.TestCase):
    def test_log_loss_by_hand_and_clipped_for_a_sure_mistake(self) -> None:
        proba = np.array([[0.8, 0.2], [0.25, 0.75]])
        expected = -(np.log(0.8) + np.log(0.75)) / 2
        self.assertAlmostEqual(log_loss([0, 1], proba, np.array([0, 1])), expected)
        sure = log_loss([1], np.array([[1.0, 0.0]]), np.array([0, 1]))
        self.assertAlmostEqual(sure, -np.log(1e-15))

    def test_brier_score_by_hand(self) -> None:
        self.assertAlmostEqual(
            brier_score([1, 0, 1], [0.9, 0.2, 0.5]), (0.01 + 0.04 + 0.25) / 3
        )

    def test_reliability_bins_and_the_expected_calibration_error(self) -> None:
        # Bin [0, 0.5]: predictions 0.2 and 0.4, one positive; bin (0.5, 1]: 0.6, 0.8 and 1.0, two positives.
        diagram = reliability([0, 1, 1, 0, 1], [0.2, 0.4, 0.6, 0.8, 1.0], bins=2)
        np.testing.assert_allclose(diagram.mean_predicted, [0.3, 0.8])
        np.testing.assert_allclose(diagram.observed, [0.5, 2 / 3])
        np.testing.assert_array_equal(diagram.count, [2, 3])
        expected = 2 / 5 * abs(0.5 - 0.3) + 3 / 5 * abs(2 / 3 - 0.8)
        self.assertAlmostEqual(diagram.expected_calibration_error(), expected)

    def test_a_probability_on_an_inner_edge_goes_to_the_bin_below(self) -> None:
        diagram = reliability([1, 0], [0.5, 0.7], bins=2)
        np.testing.assert_array_equal(diagram.count, [1, 1])
        np.testing.assert_allclose(diagram.upper, [0.5, 1.0])


if __name__ == "__main__":
    unittest.main()
