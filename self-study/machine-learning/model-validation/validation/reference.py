"""The same splits, scores, curves and searches as scikit-learn, on the same data."""

from dataclasses import dataclass

import numpy as np

from validation.case_study import CS
from validation.crossval import (
    ACCURACY,
    MSE,
    Candidate,
    cross_validate,
    learning_curve,
    nested,
    validation_curve,
)
from validation.curves import development
from validation.data import rooster, sourdough
from validation.folds import KFold, StratifiedKFold
from validation.models import Polynomial, logistic


@dataclass(frozen=True)
class Row:
    """What was compared, how many numbers, and the largest difference between ours and scikit-learn's."""

    name: str
    reference: str
    numbers: int
    gap: float


def _row(name: str, reference: str, ours, theirs) -> Row:
    ours, theirs = np.asarray(ours, dtype=float), np.asarray(theirs, dtype=float)
    if ours.shape != theirs.shape:
        raise ValueError(f"{name}: shapes {ours.shape} and {theirs.shape} differ")
    return Row(name, reference, ours.size, float(np.max(np.abs(ours - theirs))))


def fold_numbers(splitter, X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """The fold of each sample, from the validation indices of any splitter."""
    folds = np.full(len(y), -1)
    for j, (_, validation) in enumerate(splitter.split(X, y)):
        folds[validation] = j
    return folds


def sklearn_logistic(C: float = 1.0, k: int | None = None):
    """The pipeline of validation.models.logistic, made of scikit-learn's pieces."""
    from sklearn.feature_selection import SelectKBest, f_classif
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    steps = [StandardScaler()] + ([] if k is None else [SelectKBest(f_classif, k=k)])
    return make_pipeline(*steps, LogisticRegression(C=C, tol=1e-8, max_iter=10_000))


def compare() -> list[Row]:
    from sklearn import model_selection
    from sklearn.linear_model import LinearRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures

    X, y = development()
    loaves = sourdough()
    x_crow, y_crow = rooster(40)
    by_class = StratifiedKFold(5, 1)

    def sklearn_polynomial(degree: int):
        return make_pipeline(
            PolynomialFeatures(degree, include_bias=False), LinearRegression()
        )

    rows = [
        _row(
            "k-fold, fold of each sample",
            "KFold",
            fold_numbers(KFold(5), X, y),
            fold_numbers(model_selection.KFold(5), X, y),
        ),
        _row(
            "stratified, fold of each sample",
            "StratifiedKFold",
            fold_numbers(StratifiedKFold(5), X, y),
            fold_numbers(model_selection.StratifiedKFold(5), X, y),
        ),
        _row(
            "squared error of a polynomial per fold",
            "cross_val_score",
            cross_validate(
                lambda: Polynomial(5), x_crow, y_crow, KFold(5, 1), MSE
            ).validation,
            -model_selection.cross_val_score(
                sklearn_polynomial(5),
                x_crow,
                y_crow,
                cv=KFold(5, 1),
                scoring="neg_mean_squared_error",
            ),
        ),
        _row(
            "accuracy of select + logistic per fold",
            "cross_val_score",
            cross_validate(
                lambda: logistic(1.0, 20), X, y, by_class, ACCURACY
            ).validation,
            model_selection.cross_val_score(
                sklearn_logistic(1.0, 20), X, y, cv=by_class
            ),
        ),
    ]
    sizes = [30, 60, 120, 240]
    ours = learning_curve(logistic, X, y, sizes, by_class, ACCURACY, seed=None)
    _, train, validation = model_selection.learning_curve(
        sklearn_logistic(), X, y, train_sizes=sizes, cv=by_class
    )
    rows.append(
        _row(
            "learning curve",
            "learning_curve",
            [ours.train, ours.validation],
            [train, validation],
        )
    )
    degrees = list(range(1, 9))
    ours = validation_curve(Polynomial, degrees, x_crow, y_crow, KFold(5, 1), MSE)
    train, validation = model_selection.validation_curve(
        sklearn_polynomial(1),
        x_crow,
        y_crow,
        param_name="polynomialfeatures__degree",
        param_range=degrees,
        cv=KFold(5, 1),
        scoring="neg_mean_squared_error",
    )
    # An error can be in the thousands, so the curves are compared by their relative difference.
    scale = np.maximum(1.0, [ours.train, ours.validation])
    rows.append(
        _row(
            "validation curve of the degree, relative",
            "validation_curve",
            np.array([ours.train, ours.validation]) / scale,
            -np.array([train, validation]) / scale,
        )
    )
    options = [Candidate(f"C={C:g}", lambda C=C: logistic(C), "logistic") for C in CS]
    inner = StratifiedKFold(4, 2)
    table = nested(options, loaves.X, loaves.y, by_class, inner, ACCURACY)
    rows.append(
        _row(
            "nested cross-validation, outer scores",
            "GridSearchCV in cross_val_score",
            table.estimate().outer,
            model_selection.cross_val_score(
                model_selection.GridSearchCV(
                    sklearn_logistic(), {"logisticregression__C": list(CS)}, cv=inner
                ),
                loaves.X,
                loaves.y,
                cv=by_class,
            ),
        )
    )
    return rows
