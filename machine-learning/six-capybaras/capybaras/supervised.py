"""The numbers of the note on supervised learning."""

import math
from dataclasses import dataclass

import numpy as np
from classifiers import GaussianNB, LogisticRegression
from classifiers.logistic import binary_loss_and_gradient
from classifiers.metrics import accuracy, class_scores, confusion_matrix, roc_auc
from regression import alpha_max, lasso, normal_equation, ridge
from sklearn.ensemble import GradientBoostingRegressor
from trees import DecisionTree, KNearestNeighbours
from trees.impurity import decrease, entropy, gini
from validation import MSE, KFold, cross_validate, out_of_fold
from validation.models import Majority, Polynomial

from capybaras.data import NAP, SLICES, SUN, X


def losses(margins: tuple[float, ...] = (-2, -1, 0, 1, 3)) -> list[tuple[float, ...]]:
    """For each margin m: whether it is a mistake, the hinge loss and the log loss of one sample."""
    rows = []
    for m in margins:
        one, positive = np.array([[float(m)]]), np.array([1.0])
        log_loss = binary_loss_and_gradient(np.ones(1), 0.0, one, positive, None)[0]
        rows.append((m, float(m <= 0), max(0.0, 1.0 - m), log_loss))
    return rows


def line() -> tuple[float, float]:
    """The slope and the intercept of least squares."""
    model = normal_equation(X, SLICES)
    return float(model.coef_[0]), float(model.intercept_)


def regression_scores() -> dict[str, float]:
    """The errors of the line on the six capybaras."""
    slope, intercept = line()
    residuals = SLICES - (slope * SUN + intercept)
    total = float(np.sum((SLICES - SLICES.mean()) ** 2))
    squares = float(residuals @ residuals)
    return {
        "MSE": squares / len(SUN),
        "RMSE": math.sqrt(squares / len(SUN)),
        "MAE": float(np.mean(np.abs(residuals))),
        "R2": 1 - squares / total,
    }


@dataclass(frozen=True)
class DegreeRow:
    degree: int
    training: float
    held_out: float | None  # leaving one capybara out at a time
    at_zero: float  # predictions without sun, and with 7 hours of it
    at_seven: float


def degrees() -> list[DegreeRow]:
    """Polynomials of growing degree. The one of degree 5 needs all six samples, so none can be held out."""
    rows = []
    for degree in range(6):
        fitted = Polynomial(degree).fit(SUN, SLICES)
        training = float(np.mean((fitted.predict(SUN) - SLICES) ** 2))
        held_out = None
        if degree < 5:
            held_out = cross_validate(
                lambda d=degree: Polynomial(d), SUN, SLICES, KFold(6), MSE
            ).mean
        ends = fitted.predict(np.array([0.0, 7.0]))
        rows.append(DegreeRow(degree, training, held_out, *map(float, ends)))
    return rows


def shrinkage() -> tuple[list[tuple[float, float]], list[tuple[float, float]], float]:
    """The slope of Ridge and of the Lasso for a few penalties, and the penalty at which the Lasso reaches 0."""
    ridges = [(a, float(ridge(X, SLICES, a).coef_[0])) for a in (0, 1, 5, 17.5, 100)]
    lassos = [(a, float(lasso(X, SLICES, a).model.coef_[0])) for a in (0.5, 1, 2, 3)]
    return ridges, lassos, float(alpha_max(X, SLICES))


def classifiers() -> dict[str, object]:
    """How to make each classifier, with the settings of the note."""
    return {
        "majority": Majority,
        "logistic regression": lambda: LogisticRegression(C=1.0),
        "Naive Bayes": GaussianNB,
        "1 neighbour": lambda: KNearestNeighbours(1),
        "3 neighbours": lambda: KNearestNeighbours(3),
        "tree": DecisionTree,
    }


def classifier_scores() -> list[tuple[str, float, float]]:
    """The accuracy of each classifier on the six, and on each one when it is held out."""
    rows = []
    for name, make in classifiers().items():
        on_training = accuracy(NAP, make().fit(X, NAP).predict(X))
        held_out = float(np.mean(out_of_fold(make, X, NAP, KFold(6)) == NAP))
        rows.append((name, float(on_training), held_out))
    return rows


def probabilities() -> np.ndarray:
    """P(nap) of each capybara by logistic regression without a penalty."""
    return LogisticRegression(C=None).fit(X, NAP).predict_proba(X)[:, 1]


def logistic_parameters() -> tuple[float, float]:
    model = LogisticRegression(C=None).fit(X, NAP)
    return float(model.coef_[0, 0]), float(model.intercept_[0])


@dataclass(frozen=True)
class ThresholdRow:
    threshold: float
    matrix: np.ndarray  # rows: awake, asleep; columns: the answer
    accuracy: float
    precision: float
    recall: float
    f1: float


def thresholds(values: tuple[float, ...] = (0.5, 0.25)) -> list[ThresholdRow]:
    """The confusion matrix of the same probabilities cut at two places."""
    rows = []
    for threshold in values:
        answers = (probabilities() >= threshold).astype(int)
        matrix, labels = confusion_matrix(NAP, answers, labels=[0, 1])
        scores = class_scores(matrix, labels)
        numbers = (scores.precision[1], scores.recall[1], scores.f1[1])
        right = float(accuracy(NAP, answers))
        rows.append(ThresholdRow(threshold, matrix, right, *map(float, numbers)))
    return rows


def area() -> float:
    return float(roc_auc(NAP, probabilities()))


def cuts() -> list[tuple[float, float, float]]:
    """For each question "sun at most t?", the decrease of the Gini impurity and of the entropy."""
    counts = np.array([np.bincount(NAP[:k], minlength=2) for k in range(7)])
    return [
        (
            k + 0.5,
            float(decrease(counts[6], counts[k], counts[6] - counts[k], gini)),
            float(decrease(counts[6], counts[k], counts[6] - counts[k], entropy)),
        )
        for k in range(1, 6)
    ]


def naive_bayes() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The mean and the variance of the sun in each class, and P(nap) of each capybara."""
    model = GaussianNB().fit(X, NAP)
    return model.theta_[:, 0], model.var_[:, 0], model.predict_proba(X)[:, 1]


def precision_at(prevalence: float, recall: float, false_alarms: float) -> float:
    """The precision of a detector where a share `prevalence` of the samples is positive."""
    hits = prevalence * recall
    return hits / (hits + (1 - prevalence) * false_alarms)


def boosting(rounds: int = 3) -> list[float]:
    """The sum of squares that is left after 0, 1, ... trees of one question, each added whole."""
    left = [float(np.sum((SLICES - SLICES.mean()) ** 2))]
    for count in range(1, rounds + 1):
        model = GradientBoostingRegressor(
            n_estimators=count, learning_rate=1.0, max_depth=1, random_state=0
        )
        predicted = model.fit(X, SLICES).predict(X)
        left.append(float(np.sum((SLICES - predicted) ** 2)))
    return left
