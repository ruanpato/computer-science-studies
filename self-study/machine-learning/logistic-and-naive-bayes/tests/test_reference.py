"""The comparison with scikit-learn on the same data: parameters, probabilities, metrics and calibration.

The data is synthetic and made from fixed seeds, so these tests need no dataset."""

import unittest

import numpy as np
from scipy import sparse
from sklearn import calibration, isotonic, linear_model, metrics, naive_bayes
from sklearn.frozen import FrozenEstimator

from classifiers.calibration import CalibratedClassifier, IsotonicCalibration
from classifiers.data import Standardiser, stratified_split
from classifiers.experiments import parameters
from classifiers.logistic import LogisticRegression
from classifiers.metrics import (
    brier_score,
    class_scores,
    confusion_matrix,
    log_loss,
    reliability,
    roc_auc,
    roc_curve,
)
from classifiers.naive_bayes import GaussianNB, MultinomialNB


def blobs(n: int, k: int, d: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    y = rng.integers(0, k, n)
    centres = rng.normal(0.0, 1.5, (k, d))
    return centres[y] + rng.standard_normal((n, d)) * rng.uniform(0.5, 2.0, d), y


def counts(n: int, k: int, d: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    y = rng.integers(0, k, n)
    profiles = rng.dirichlet(np.ones(d), k)
    return np.array([rng.multinomial(20, profiles[c]) for c in y], dtype=float), y


def split_scaled(X: np.ndarray, y: np.ndarray, seed: int):
    train, test = stratified_split(y, (0.75, 0.25), seed)
    scaler = Standardiser().fit(X[train])
    return scaler.transform(X[train]), y[train], scaler.transform(X[test]), y[test]


class LogisticAgainstScikitLearn(unittest.TestCase):
    def check(self, k: int, C: float, seed: int) -> None:
        X, y = blobs(300, k, 4, seed)
        X_train, y_train, X_test, _ = split_scaled(X, y, seed)
        ours = LogisticRegression(C=C).fit(X_train, y_train)
        theirs = linear_model.LogisticRegression(C=C, tol=1e-10, max_iter=100000).fit(
            X_train, y_train
        )
        np.testing.assert_allclose(
            parameters("logistic", ours), parameters("logistic", theirs), atol=1e-5
        )
        np.testing.assert_allclose(
            ours.predict_proba(X_test), theirs.predict_proba(X_test), atol=1e-6
        )
        np.testing.assert_array_equal(ours.predict(X_test), theirs.predict(X_test))

    def test_binary_with_three_penalties(self) -> None:
        for C in (0.1, 1.0, 10.0):
            with self.subTest(C=C):
                self.check(2, C, 21)

    def test_softmax_with_three_and_five_classes(self) -> None:
        for k in (3, 5):
            with self.subTest(k=k):
                self.check(k, 1.0, 22)


class NaiveBayesAgainstScikitLearn(unittest.TestCase):
    def test_gaussian(self) -> None:
        X, y = blobs(300, 3, 4, 23)
        ours, theirs = GaussianNB().fit(X, y), naive_bayes.GaussianNB().fit(X, y)
        np.testing.assert_allclose(ours.theta_, theirs.theta_, rtol=1e-12)
        np.testing.assert_allclose(ours.var_, theirs.var_, rtol=1e-10)
        np.testing.assert_allclose(
            ours.predict_proba(X), theirs.predict_proba(X), atol=1e-12
        )

    def test_multinomial_with_two_smoothings_dense_and_sparse(self) -> None:
        X, y = counts(200, 4, 12, 24)
        for alpha in (1.0, 0.25):
            theirs = naive_bayes.MultinomialNB(alpha=alpha).fit(X, y)
            for data in (X, sparse.csr_matrix(X)):
                with self.subTest(alpha=alpha, sparse=sparse.issparse(data)):
                    ours = MultinomialNB(alpha=alpha).fit(data, y)
                    np.testing.assert_allclose(
                        ours.feature_log_prob_, theirs.feature_log_prob_, rtol=1e-12
                    )
                    np.testing.assert_allclose(
                        ours.predict_proba(data), theirs.predict_proba(X), atol=1e-12
                    )


class MetricsAgainstScikitLearn(unittest.TestCase):
    rng = np.random.default_rng(25)
    y = rng.integers(0, 2, 400)
    p = np.clip(0.35 * y + rng.random(400) * 0.65, 0.0, 1.0).round(2)
    labels3 = rng.integers(0, 3, 400)
    guess3 = np.where(rng.random(400) < 0.6, labels3, rng.integers(0, 3, 400))

    def test_confusion_matrix_precision_recall_f1(self) -> None:
        matrix, labels = confusion_matrix(self.labels3, self.guess3)
        np.testing.assert_array_equal(
            matrix, metrics.confusion_matrix(self.labels3, self.guess3)
        )
        scores = class_scores(matrix, labels)
        p, r, f, s = metrics.precision_recall_fscore_support(self.labels3, self.guess3)
        np.testing.assert_allclose(scores.precision, p)
        np.testing.assert_allclose(scores.recall, r)
        np.testing.assert_allclose(scores.f1, f)
        np.testing.assert_array_equal(scores.support, s)
        for kind in ("macro", "weighted"):
            expected = metrics.f1_score(self.labels3, self.guess3, average=kind)
            self.assertAlmostEqual(scores.average(kind)[2], expected)

    def test_roc_curve_and_area(self) -> None:
        fpr, tpr, thresholds = roc_curve(self.y, self.p)
        ref_fpr, ref_tpr, ref_thresholds = metrics.roc_curve(
            self.y, self.p, drop_intermediate=False
        )
        np.testing.assert_allclose(fpr, ref_fpr)
        np.testing.assert_allclose(tpr, ref_tpr)
        np.testing.assert_allclose(thresholds[1:], ref_thresholds[1:])
        self.assertAlmostEqual(
            roc_auc(self.y, self.p), metrics.roc_auc_score(self.y, self.p)
        )

    def test_log_loss_brier_and_reliability(self) -> None:
        proba = np.column_stack([1 - self.p, self.p])
        self.assertAlmostEqual(
            log_loss(self.y, proba, np.array([0, 1])), metrics.log_loss(self.y, proba)
        )
        self.assertAlmostEqual(
            brier_score(self.y, self.p), metrics.brier_score_loss(self.y, self.p)
        )
        diagram = reliability(self.y, self.p, bins=8)
        observed, predicted = calibration.calibration_curve(self.y, self.p, n_bins=8)
        np.testing.assert_allclose(diagram.observed, observed)
        np.testing.assert_allclose(diagram.mean_predicted, predicted)


class CalibrationAgainstScikitLearn(unittest.TestCase):
    def setUp(self) -> None:
        X, y = blobs(600, 2, 3, 26)
        train, calib, test = stratified_split(y, (0.5, 0.25, 0.25), 26)
        self.model = linear_model.LogisticRegression(C=0.05).fit(X[train], y[train])
        self.calib = X[calib], y[calib]
        self.test = X[test]

    def test_platt_scaling_on_the_same_scores(self) -> None:
        ours = CalibratedClassifier(self.model, "platt").fit(*self.calib)
        theirs = calibration.CalibratedClassifierCV(
            FrozenEstimator(self.model), method="sigmoid"
        )
        theirs.fit(*self.calib)
        np.testing.assert_allclose(
            ours.predict_proba(self.test), theirs.predict_proba(self.test), atol=1e-5
        )

    def test_isotonic_regression_on_the_same_scores(self) -> None:
        scores = self.model.decision_function(self.calib[0])
        ours = IsotonicCalibration().fit(scores, self.calib[1])
        theirs = isotonic.IsotonicRegression(out_of_bounds="clip").fit(
            scores, self.calib[1]
        )
        grid = self.model.decision_function(self.test)
        np.testing.assert_allclose(ours.predict(grid), theirs.predict(grid), atol=1e-12)
        wrapped = CalibratedClassifier(self.model, "isotonic").fit(*self.calib)
        reference = calibration.CalibratedClassifierCV(
            FrozenEstimator(self.model), method="isotonic"
        )
        reference.fit(*self.calib)
        np.testing.assert_allclose(
            wrapped.predict_proba(self.test),
            reference.predict_proba(self.test),
            atol=1e-12,
        )


if __name__ == "__main__":
    unittest.main()
