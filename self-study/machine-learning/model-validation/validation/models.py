"""The models this work validates: polynomials by the solvers of regression, and the classifiers of classifiers."""

from dataclasses import dataclass, field

import numpy as np

from validation import neighbours  # noqa: F401  (puts regression and classifiers on the path)
from validation.pipeline import Pipeline, SelectBest, Standardise

from classifiers import GaussianNB, LogisticRegression  # isort: skip
from regression import normal_equation, ridge  # isort: skip


@dataclass
class Polynomial:
    """y = b + w_1 x + ... + w_d x^d by least squares (QR), or with Ridge's alpha ||w||^2 when alpha > 0.

    x is one number per sample, best between -1 and 1. Degree 0 predicts the mean of y.
    """

    degree: int
    alpha: float = 0.0

    def __post_init__(self) -> None:
        if self.degree < 0 or self.alpha < 0:
            raise ValueError(
                f"the degree and alpha must be 0 or more, not {self.degree} and {self.alpha}"
            )

    def _powers(self, x: np.ndarray) -> np.ndarray:
        x = np.asarray(x, dtype=float).ravel()
        return np.vander(x, self.degree + 1, increasing=True)[:, 1:]

    def fit(self, x: np.ndarray, y: np.ndarray) -> "Polynomial":
        y = np.asarray(y, dtype=float)
        if self.degree == 0:
            self.mean_ = float(y.mean())
            return self
        if self.alpha > 0:
            self.line_ = ridge(self._powers(x), y, self.alpha)
            return self
        if len(y) <= self.degree:
            raise ValueError(
                f"a polynomial of degree {self.degree} needs at least {self.degree + 1} samples, not {len(y)}"
            )
        self.line_ = normal_equation(self._powers(x), y, "qr")
        return self

    def predict(self, x: np.ndarray) -> np.ndarray:
        if self.degree == 0:
            return np.full(len(x), self.mean_)
        return self.line_.predict(self._powers(x))


@dataclass
class Majority:
    """Predicts the most common class of the training part for every sample."""

    label_: object = field(init=False, repr=False)

    def fit(self, X: np.ndarray, y: np.ndarray) -> "Majority":
        labels, counts = np.unique(y, return_counts=True)
        self.label_ = labels[np.argmax(counts)]
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        return np.full(len(X), self.label_)


def logistic(C: float = 1.0, k: int | None = None) -> Pipeline:
    """Standardise, keep the k best features (all of them when k is None), then logistic regression."""
    steps = [Standardise()] + ([] if k is None else [SelectBest(k)])
    return Pipeline(*steps, LogisticRegression(C=C, tol=1e-5))


def gaussian(k: int | None = None) -> Pipeline:
    """Standardise, keep the k best features (all of them when k is None), then the Gaussian Naive Bayes."""
    steps = [Standardise()] + ([] if k is None else [SelectBest(k)])
    return Pipeline(*steps, GaussianNB())
