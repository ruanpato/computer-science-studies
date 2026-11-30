"""The experiments the interface, the demo and the charts share: split a dataset, fit each model, score it,
compare it with scikit-learn on the same split, and calibrate it."""

from dataclasses import dataclass

import numpy as np

from classifiers.calibration import CalibratedClassifier
from classifiers.data import Dataset, Standardiser, stratified_split
from classifiers.logistic import LogisticRegression
from classifiers.metrics import (
    accuracy,
    brier_score,
    class_scores,
    confusion_matrix,
    log_loss,
    one_vs_rest_auc,
    reliability,
    roc_auc,
)
from classifiers.naive_bayes import GaussianNB, MultinomialNB


@dataclass
class Split:
    """The parts of a dataset, raw and standardised with the mean and sd of the training part."""

    train: np.ndarray
    test: np.ndarray
    calibration: np.ndarray | None
    standardiser: Standardiser

    def raw(self, dataset: Dataset, part: str) -> tuple[np.ndarray, np.ndarray]:
        rows = getattr(self, part)
        return dataset.X[rows], dataset.y[rows]

    def scaled(self, dataset: Dataset, part: str) -> tuple[np.ndarray, np.ndarray]:
        X, y = self.raw(dataset, part)
        return self.standardiser.transform(X), y


def split(dataset: Dataset, seed: int, calibration: bool = False) -> Split:
    """75% to train and 25% to test or, with calibration, 60% to train, 20% to calibrate and 20% to test."""
    if calibration:
        train, calib, test = stratified_split(dataset.y, (0.6, 0.2, 0.2), seed)
    else:
        (train, test), calib = stratified_split(dataset.y, (0.75, 0.25), seed), None
    return Split(train, test, calib, Standardiser().fit(dataset.X[train]))


MODELS = ("logistic", "gaussian-nb", "multinomial-nb")


def model_names(dataset: Dataset) -> list[str]:
    """The multinomial Naive Bayes needs counts, so it is fitted only to datasets of counts."""
    return [name for name in MODELS if name != "multinomial-nb" or dataset.counts]


def make(name: str, C: float = 1.0, alpha: float = 1.0):
    if name == "logistic":
        return LogisticRegression(C=C)
    if name == "gaussian-nb":
        return GaussianNB()
    if name == "multinomial-nb":
        return MultinomialNB(alpha=alpha)
    raise ValueError(f"unknown model {name!r}; choose one of {', '.join(MODELS)}")


def make_reference(name: str, C: float = 1.0, alpha: float = 1.0):
    """The scikit-learn model that minimises the same objective, with a tight tolerance."""
    from sklearn import linear_model, naive_bayes

    if name == "logistic":
        return linear_model.LogisticRegression(C=C, tol=1e-10, max_iter=100000)
    if name == "gaussian-nb":
        return naive_bayes.GaussianNB()
    return naive_bayes.MultinomialNB(alpha=alpha)


def inputs(
    name: str, dataset: Dataset, parts: Split, part: str
) -> tuple[np.ndarray, np.ndarray]:
    """Logistic regression and the Gaussian model see standardised features; the multinomial sees counts."""
    return (
        parts.raw(dataset, part)
        if name == "multinomial-nb"
        else parts.scaled(dataset, part)
    )


@dataclass
class Scores:
    accuracy: float
    macro_f1: float
    auc: float  # the ROC area for two classes; the mean one-vs-rest area otherwise
    log_loss: float
    brier: float | None  # two classes only
    matrix: np.ndarray
    labels: np.ndarray


def score(model, X: np.ndarray, y: np.ndarray) -> Scores:
    proba = model.predict_proba(X)
    predicted = model.predict(X)
    matrix, labels = confusion_matrix(y, predicted, labels=model.classes_)
    binary = len(model.classes_) == 2
    positive = y == model.classes_[-1]
    return Scores(
        accuracy=accuracy(y, predicted),
        macro_f1=class_scores(matrix, labels).average("macro")[2],
        auc=roc_auc(positive, proba[:, 1])
        if binary
        else float(one_vs_rest_auc(y, proba, model.classes_).mean()),
        log_loss=log_loss(y, proba, model.classes_),
        brier=brier_score(positive, proba[:, 1]) if binary else None,
        matrix=matrix,
        labels=labels,
    )


def parameters(name: str, model) -> np.ndarray:
    """The fitted parameters as one vector, in the same layout for our model and scikit-learn's.

    The softmax intercepts are only defined up to a common shift, so they are centred first."""
    if name == "logistic":
        intercept = np.asarray(model.intercept_, dtype=float)
        if intercept.size > 1:
            intercept = intercept - intercept.mean()
        return np.concatenate([np.ravel(model.coef_), intercept])
    if name == "gaussian-nb":
        return np.concatenate([model.theta_.ravel(), model.var_.ravel()])
    return model.feature_log_prob_.ravel()


@dataclass
class Comparison:
    model: str
    ours: Scores
    reference: Scores
    max_probability_gap: float
    max_parameter_gap: float
    iterations: int | None


def compare(
    dataset: Dataset, seed: int, C: float = 1.0, alpha: float = 1.0
) -> list[Comparison]:
    """Fit each model and its scikit-learn counterpart on the same training part, and score both on the
    same test part."""
    parts = split(dataset, seed)
    rows = []
    for name in model_names(dataset):
        X_train, y_train = inputs(name, dataset, parts, "train")
        X_test, y_test = inputs(name, dataset, parts, "test")
        ours = make(name, C, alpha).fit(X_train, y_train)
        reference = make_reference(name, C, alpha).fit(X_train, y_train)
        rows.append(
            Comparison(
                model=name,
                ours=score(ours, X_test, y_test),
                reference=score(reference, X_test, y_test),
                max_probability_gap=float(
                    np.max(
                        np.abs(
                            ours.predict_proba(X_test) - reference.predict_proba(X_test)
                        )
                    )
                ),
                max_parameter_gap=float(
                    np.max(np.abs(parameters(name, ours) - parameters(name, reference)))
                ),
                iterations=getattr(ours, "n_iter_", None),
            )
        )
    return rows


@dataclass
class CalibrationRow:
    model: str
    method: str  # "none", "platt" or "isotonic"
    log_loss: float
    brier: float
    ece: float
    accuracy: float
    p_test: np.ndarray
    y_test: np.ndarray


def calibrate(dataset: Dataset, seed: int, bins: int = 10) -> list[CalibrationRow]:
    """For a dataset of two classes: each model fitted on the training part, then its probabilities on the
    test part as they come and after Platt scaling and isotonic regression fitted on the calibration part."""
    if len(dataset.class_names) != 2:
        raise ValueError("calibration is done here for two classes only")
    parts = split(dataset, seed, calibration=True)
    rows = []
    for name in model_names(dataset):
        X_train, y_train = inputs(name, dataset, parts, "train")
        X_cal, y_cal = inputs(name, dataset, parts, "calibration")
        X_test, y_test = inputs(name, dataset, parts, "test")
        base = make(name).fit(X_train, y_train)
        candidates = [("none", base)] + [
            (method, CalibratedClassifier(base, method).fit(X_cal, y_cal))
            for method in ("platt", "isotonic")
        ]
        positive = y_test == base.classes_[1]
        for method, model in candidates:
            p = model.predict_proba(X_test)[:, 1]
            rows.append(
                CalibrationRow(
                    model=name,
                    method=method,
                    log_loss=log_loss(
                        y_test, model.predict_proba(X_test), base.classes_
                    ),
                    brier=brier_score(positive, p),
                    ece=reliability(positive, p, bins).expected_calibration_error(),
                    accuracy=accuracy(y_test, model.predict(X_test)),
                    p_test=p,
                    y_test=positive.astype(int),
                )
            )
    return rows
