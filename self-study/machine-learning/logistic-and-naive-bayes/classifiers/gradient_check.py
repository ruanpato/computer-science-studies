"""The gradient of the loss checked against central finite differences."""

from collections.abc import Callable

import numpy as np

from classifiers.logistic import binary_loss_and_gradient, softmax_loss_and_gradient


def numerical_gradient(
    f: Callable[[np.ndarray], float], x: np.ndarray, h: float = 1e-6
) -> np.ndarray:
    """(f(x + h e_j) - f(x - h e_j)) / 2h for each coordinate j; the error is O(h^2)."""
    grad = np.zeros_like(x, dtype=float)
    for j in np.ndindex(x.shape):
        step = np.zeros_like(x, dtype=float)
        step[j] = h
        grad[j] = (f(x + step) - f(x - step)) / (2.0 * h)
    return grad


def relative_error(a: np.ndarray, b: np.ndarray) -> float:
    """max |a - b| / max(|a|, |b|, 1e-8), coordinate by coordinate."""
    scale = np.maximum(np.maximum(np.abs(a), np.abs(b)), 1e-8)
    return float(np.max(np.abs(a - b) / scale))


def check_binary(
    seed: int = 0, n: int = 40, d: int = 5, C: float | None = 0.7
) -> float:
    """The largest relative error of the sigmoid gradient at a random point on random data."""
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((n, d))
    y = (rng.random(n) < 0.5).astype(float)
    params = rng.standard_normal(d + 1)

    def f(p: np.ndarray) -> float:
        return binary_loss_and_gradient(p[:d], p[d], X, y, C)[0]

    _, gw, gb = binary_loss_and_gradient(params[:d], params[d], X, y, C)
    return relative_error(np.append(gw, gb), numerical_gradient(f, params))


def check_softmax(
    seed: int = 0, n: int = 40, d: int = 4, k: int = 3, C: float | None = 0.7
) -> float:
    """The largest relative error of the softmax gradient at a random point on random data."""
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((n, d))
    Y = np.eye(k)[rng.integers(0, k, n)]
    params = rng.standard_normal((d + 1, k))

    def f(p: np.ndarray) -> float:
        return softmax_loss_and_gradient(p[:d], p[d], X, Y, C)[0]

    _, gW, gb = softmax_loss_and_gradient(params[:d], params[d], X, Y, C)
    return relative_error(np.vstack([gW, gb]), numerical_gradient(f, params))
