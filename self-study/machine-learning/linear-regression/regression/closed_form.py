"""Least squares and Ridge in closed form, solved with the linear algebra of mathematics-for-computing.

The intercept is handled by centring: with x-bar and y-bar the means of the training data, the slope w
solves the problem on X - x-bar and y - y-bar, and b = y-bar - x-bar^T w. The penalty of Ridge then leaves
b alone, as scikit-learn does.
"""

from dataclasses import dataclass

import numpy as np
from linear_algebra import cholesky, cholesky_solve, lstsq_normal, lstsq_qr

METHODS = ("cholesky", "qr")


@dataclass(frozen=True)
class LinearModel:
    """y-hat = X w + b. `iterations` is None for a closed form."""

    coef_: np.ndarray
    intercept_: float
    iterations: int | None = None

    def predict(self, X: np.ndarray) -> np.ndarray:
        return np.asarray(X, dtype=float) @ self.coef_ + self.intercept_


def centre(
    X: np.ndarray, y: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    x_mean, y_mean = X.mean(axis=0), float(y.mean())
    return X - x_mean, y - y_mean, x_mean, y_mean


def _checked_method(method: str) -> None:
    if method not in METHODS:
        raise ValueError(f'method must be "cholesky" or "qr", not "{method}"')


def normal_equation(
    X: np.ndarray, y: np.ndarray, method: str = "cholesky"
) -> LinearModel:
    """Ordinary least squares, min ||X w + b - y||^2.

    "cholesky" solves the normal equations X^T X w = X^T y with A = L L^T; "qr" factors X = Q R and solves
    R w = Q^T y, which never forms X^T X and so keeps twice as many digits on ill-conditioned data.
    """
    _checked_method(method)
    Xc, yc, x_mean, y_mean = centre(X, y)
    w = lstsq_normal(Xc, yc) if method == "cholesky" else lstsq_qr(Xc, yc)
    return LinearModel(w, y_mean - float(x_mean @ w))


def ridge(
    X: np.ndarray, y: np.ndarray, alpha: float, method: str = "cholesky"
) -> LinearModel:
    """Ridge regression, min ||X w + b - y||^2 + alpha ||w||^2, the objective of scikit-learn's Ridge.

    "cholesky": (X^T X + alpha I) w = X^T y, whose matrix is positive definite for any alpha > 0.
    "qr": the same w is the least-squares solution of the taller system [X; sqrt(alpha) I] w = [y; 0],
    because its residual is ||X w - y||^2 + alpha ||w||^2.
    """
    _checked_method(method)
    if alpha < 0:
        raise ValueError(f"alpha must be 0 or more, not {alpha}")
    Xc, yc, x_mean, y_mean = centre(X, y)
    d = Xc.shape[1]
    if method == "cholesky":
        w = cholesky_solve(cholesky(Xc.T @ Xc + alpha * np.eye(d)), Xc.T @ yc)
    else:
        tall = np.vstack([Xc, np.sqrt(alpha) * np.eye(d)])
        w = lstsq_qr(tall, np.concatenate([yc, np.zeros(d)]))
    return LinearModel(w, y_mean - float(x_mean @ w))


def ridge_path(X: np.ndarray, y: np.ndarray, alphas: np.ndarray) -> np.ndarray:
    """The Ridge coefficients for each alpha, one row per alpha, by Cholesky."""
    return np.array([ridge(X, y, float(a)).coef_ for a in alphas])
