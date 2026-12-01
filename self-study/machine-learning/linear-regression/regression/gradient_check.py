"""The gradient of J checked against central finite differences."""

from collections.abc import Callable

import numpy as np

from regression.descent import loss_and_gradient


def numerical_gradient(
    f: Callable[[np.ndarray], float], x: np.ndarray, h: float = 1e-6
) -> np.ndarray:
    """(f(x + h e_j) - f(x - h e_j)) / 2h for each coordinate j; the error is O(h^2)."""
    grad = np.zeros_like(x, dtype=float)
    for j in range(x.size):
        step = np.zeros_like(x, dtype=float)
        step[j] = h
        grad[j] = (f(x + step) - f(x - step)) / (2.0 * h)
    return grad


def relative_error(a: np.ndarray, b: np.ndarray) -> float:
    """max |a - b| / max(|a|, |b|, 1e-8), coordinate by coordinate."""
    scale = np.maximum(np.maximum(np.abs(a), np.abs(b)), 1e-8)
    return float(np.max(np.abs(a - b) / scale))


def check(
    seed: int = 0, n: int = 50, d: int = 4, alpha: float = 0.0, batch: int | None = None
) -> float:
    """The largest relative error of grad J at a random point of random data.

    With `batch`, J is that of the first `batch` rows with the penalty of all n, as in a mini-batch step.
    """
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((n, d))
    y = X @ rng.standard_normal(d) + rng.standard_normal(n)
    rows = slice(0, batch or n)
    params = rng.standard_normal(d + 1)

    def f(p: np.ndarray) -> float:
        return loss_and_gradient(p[:d], p[d], X[rows], y[rows], alpha, n)[0]

    _, gw, gb = loss_and_gradient(params[:d], params[d], X[rows], y[rows], alpha, n)
    return relative_error(np.append(gw, gb), numerical_gradient(f, params))
