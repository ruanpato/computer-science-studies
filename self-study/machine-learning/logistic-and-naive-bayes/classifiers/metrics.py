"""Metrics of a classifier: the confusion matrix and what follows from it, the ROC curve and its area,
and the scores of predicted probabilities (log loss, Brier score, reliability and calibration error)."""

from dataclasses import dataclass

import numpy as np


def confusion_matrix(y_true, y_pred, labels=None) -> tuple[np.ndarray, np.ndarray]:
    """Counts C[i, j] of samples of true class labels[i] predicted as labels[j], and the labels."""
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    if labels is None:
        labels = np.unique(np.concatenate([y_true, y_pred]))
    labels = np.asarray(labels)
    index = {label: i for i, label in enumerate(labels.tolist())}
    matrix = np.zeros((len(labels), len(labels)), dtype=int)
    for t, p in zip(y_true.tolist(), y_pred.tolist(), strict=True):
        if t in index and p in index:
            matrix[index[t], index[p]] += 1
    return matrix, labels


def _ratio(numerator: np.ndarray, denominator: np.ndarray) -> np.ndarray:
    """numerator / denominator, with 0 where the denominator is 0."""
    numerator = np.asarray(numerator, dtype=float)
    denominator = np.asarray(denominator, dtype=float)
    out = np.zeros_like(numerator)
    np.divide(numerator, denominator, out=out, where=denominator != 0)
    return out


@dataclass(frozen=True)
class ClassScores:
    """Precision, recall, F1 and support of each class, in the order of the labels."""

    labels: np.ndarray
    precision: np.ndarray
    recall: np.ndarray
    f1: np.ndarray
    support: np.ndarray

    def average(self, kind: str) -> tuple[float, float, float]:
        """Macro (each class counts the same) or weighted (each class by its support) precision, recall, F1."""
        if kind == "macro":
            weights = np.ones(len(self.labels))
        elif kind == "weighted":
            weights = self.support.astype(float)
        else:
            raise ValueError(f"kind must be 'macro' or 'weighted', not {kind!r}")
        weights = weights / weights.sum()
        return (
            float(weights @ self.precision),
            float(weights @ self.recall),
            float(weights @ self.f1),
        )


def class_scores(matrix: np.ndarray, labels) -> ClassScores:
    """From a confusion matrix: precision TP / (TP + FP), recall TP / (TP + FN) and F1, their harmonic mean."""
    tp = np.diag(matrix).astype(float)
    predicted = matrix.sum(axis=0)
    actual = matrix.sum(axis=1)
    precision = _ratio(tp, predicted)
    recall = _ratio(tp, actual)
    f1 = _ratio(
        2 * tp, predicted + actual
    )  # = 2 P R / (P + R), with no 0/0 when both are 0
    return ClassScores(np.asarray(labels), precision, recall, f1, actual)


def accuracy(y_true, y_pred) -> float:
    return float(np.mean(np.asarray(y_true) == np.asarray(y_pred)))


def micro_f1(matrix: np.ndarray) -> float:
    """Micro-averaged F1 pools every decision; for single-label data it equals the accuracy."""
    return float(np.trace(matrix) / matrix.sum())


def roc_curve(y_true, scores) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """False and true positive rates for each threshold, from the largest score down.

    y_true holds 1 for positives and 0 for negatives. A sample is called positive when its score is at least
    the threshold; tied scores enter together, so the curve moves diagonally across them. The first point
    is (0, 0), with threshold +infinity.
    """
    y_true = np.asarray(y_true).astype(bool)
    scores = np.asarray(scores, dtype=float)
    positives = y_true.sum()
    negatives = len(y_true) - positives
    if positives == 0 or negatives == 0:
        raise ValueError("the ROC curve needs both positive and negative samples")
    order = np.argsort(-scores, kind="mergesort")
    scores, y_true = scores[order], y_true[order]
    last_of_each_value = np.r_[np.flatnonzero(np.diff(scores)), len(scores) - 1]
    tps = np.cumsum(y_true)[last_of_each_value]
    fps = (last_of_each_value + 1) - tps
    fpr = np.r_[0.0, fps / negatives]
    tpr = np.r_[0.0, tps / positives]
    thresholds = np.r_[np.inf, scores[last_of_each_value]]
    return fpr, tpr, thresholds


def auc(x: np.ndarray, y: np.ndarray) -> float:
    """The area under a curve by the trapezoidal rule; x must be increasing."""
    return float(np.sum(np.diff(x) * (y[1:] + y[:-1]) / 2.0))


def roc_auc(y_true, scores) -> float:
    fpr, tpr, _ = roc_curve(y_true, scores)
    return auc(fpr, tpr)


def rank_auc(y_true, scores) -> float:
    """The same area counted as a probability: P(score of a positive > score of a negative), ties as 1/2."""
    y_true = np.asarray(y_true).astype(bool)
    scores = np.asarray(scores, dtype=float)
    pos, neg = scores[y_true], scores[~y_true]
    greater = (pos[:, np.newaxis] > neg[np.newaxis, :]).sum()
    ties = (pos[:, np.newaxis] == neg[np.newaxis, :]).sum()
    return float((greater + 0.5 * ties) / (len(pos) * len(neg)))


def one_vs_rest_auc(y_true, proba: np.ndarray, classes) -> np.ndarray:
    """The ROC area of each class against all others, scored by its column of probabilities."""
    y_true = np.asarray(y_true)
    return np.array([roc_auc(y_true == c, proba[:, i]) for i, c in enumerate(classes)])


def log_loss(y_true, proba: np.ndarray, classes, floor: float = 1e-15) -> float:
    """The mean of -log P(true class); probabilities are clipped to [floor, 1] so that a sure mistake is finite."""
    index = np.searchsorted(classes, np.asarray(y_true))
    p = proba[np.arange(len(index)), index]
    return float(-np.mean(np.log(np.clip(p, floor, 1.0))))


def brier_score(y_true, p_positive) -> float:
    """The mean squared distance between the predicted probability of the positive class and the outcome."""
    y = np.asarray(y_true, dtype=float)
    return float(np.mean((np.asarray(p_positive, dtype=float) - y) ** 2))


@dataclass(frozen=True)
class Reliability:
    """For each non-empty bin of predicted probability: its mean prediction, the observed frequency of
    positives and the number of samples. A calibrated model has mean_predicted close to observed."""

    mean_predicted: np.ndarray
    observed: np.ndarray
    count: np.ndarray
    lower: np.ndarray
    upper: np.ndarray

    def expected_calibration_error(self) -> float:
        """sum over bins of (count / n) |observed - mean predicted|."""
        weights = self.count / self.count.sum()
        return float(np.sum(weights * np.abs(self.observed - self.mean_predicted)))


def reliability(y_true, p_positive, bins: int = 10) -> Reliability:
    """Bins of equal width on [0, 1]; a probability on an inner edge goes to the bin below it."""
    y = np.asarray(y_true, dtype=float)
    p = np.asarray(p_positive, dtype=float)
    edges = np.linspace(0.0, 1.0, bins + 1)
    which = np.searchsorted(edges[1:-1], p, side="left")
    count = np.bincount(which, minlength=bins)
    sums = np.bincount(which, weights=p, minlength=bins)
    hits = np.bincount(which, weights=y, minlength=bins)
    full = count > 0
    return Reliability(
        mean_predicted=sums[full] / count[full],
        observed=hits[full] / count[full],
        count=count[full],
        lower=edges[:-1][full],
        upper=edges[1:][full],
    )
