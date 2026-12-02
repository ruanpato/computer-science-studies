"""The learning and validation curves that the interface, the demo and the charts show."""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from validation.case_study import CS, cut
from validation.crossval import (
    ACCURACY,
    MSE,
    Curve,
    Metric,
    learning_curve,
    validation_curve,
)
from validation.data import (
    breast_cancer,
    rooster,
    rooster_risk,
)
from validation.folds import KFold, StratifiedKFold
from validation.models import Polynomial, logistic

DATASETS = ("rooster", "breast-cancer")
POOL = 200  # crows behind the learning curves
CROWS = 40  # crows behind the validation curve
SIZES = {"rooster": (20, 30, 50, 80, 160), "breast-cancer": (30, 60, 120, 240, 340)}


@dataclass(frozen=True)
class Shown:
    title: str
    setting: str
    metric: Metric
    curve: Curve
    truth: np.ndarray | None = None  # the risk of each value, when the data is invented


def development() -> tuple[np.ndarray, np.ndarray]:
    """The development part of the case study. No curve reads the part that the study holds out."""
    cancer = breast_cancer()
    part, _ = cut(cancer.y)
    return cancer.X[part], cancer.y[part]


def learning(
    dataset: str, setting: float, seed: int, sizes: Sequence[int] | None = None
) -> Shown:
    """The learning curve of a polynomial of degree `setting`, or of logistic regression with C = `setting`."""
    sizes = sizes or SIZES[dataset]
    if dataset == "rooster":
        degree = int(setting)
        x, y = rooster(POOL, seed)
        curve = learning_curve(
            lambda: Polynomial(degree), x, y, sizes, KFold(5, seed), MSE, seed
        )
        return Shown(f"a polynomial of degree {degree}", "crows", MSE, curve)
    X, y = development()
    curve = learning_curve(
        lambda: logistic(setting),
        X,
        y,
        sizes,
        StratifiedKFold(5, seed),
        ACCURACY,
        seed,
    )
    return Shown(f"logistic regression, C={setting:g}", "samples", ACCURACY, curve)


def validation(dataset: str, seed: int) -> Shown:
    """The validation curve of the degree of a polynomial, or of C in logistic regression."""
    if dataset == "rooster":
        x, y = rooster(CROWS, seed)
        degrees = list(range(13))
        curve = validation_curve(Polynomial, degrees, x, y, KFold(5, seed), MSE)
        truth = np.array(
            [rooster_risk(Polynomial(degree).fit(x, y).predict) for degree in degrees]
        )
        return Shown(f"polynomials on {CROWS} crows", "degree", MSE, curve, truth)
    X, y = development()
    curve = validation_curve(
        logistic, list(CS), X, y, StratifiedKFold(5, seed), ACCURACY
    )
    return Shown(f"logistic regression on {len(y)} samples", "C", ACCURACY, curve)
