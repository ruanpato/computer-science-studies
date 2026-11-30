"""Numerical gradients by central finite differences, to check backpropagation.

For each parameter theta_j, with every other parameter fixed:

    dL/dtheta_j ~ (L(theta + h e_j) - L(theta - h e_j)) / (2h)

The error of this estimate is O(h^2). The analytic gradient g and the numerical one n are compared with
the relative error |g - n| / max(|g| + |n|, tiny); with h = 1e-5 in double precision a correct gradient
gives about 1e-8 or less, and a wrong one gives something near 1.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from collections.abc import Callable

    from neuralnet.network import Network

STEP = 1e-5
TOLERANCE = 1e-6


def numerical_gradient(f: Callable[[], float], param: np.ndarray, h: float = STEP) -> np.ndarray:
    """Central differences of f() with respect to each entry of `param`, which is changed in place
    and restored."""
    grad = np.zeros_like(param)
    flat, out = param.reshape(-1), grad.reshape(-1)
    for j in range(flat.size):
        saved = flat[j]
        flat[j] = saved + h
        plus = f()
        flat[j] = saved - h
        minus = f()
        flat[j] = saved
        out[j] = (plus - minus) / (2 * h)
    return grad


def relative_error(analytic: np.ndarray, numerical: np.ndarray) -> float:
    """The largest |g - n| / (|g| + |n|) over the entries, with 0 where both are 0."""
    diff = np.abs(analytic - numerical)
    scale = np.abs(analytic) + np.abs(numerical)
    ratio = np.divide(diff, scale, out=np.zeros_like(diff), where=scale > 1e-12)
    return float(ratio.max(initial=0.0))


@dataclass
class LayerCheck:
    """The comparison for one parameter array of one layer."""

    layer: int
    name: str  # "W" or "b"
    shape: tuple[int, ...]
    analytic: np.ndarray
    numerical: np.ndarray

    @property
    def error(self) -> float:
        return relative_error(self.analytic, self.numerical)

    @property
    def max_abs_difference(self) -> float:
        return float(np.abs(self.analytic - self.numerical).max(initial=0.0))

    def passed(self, tolerance: float = TOLERANCE) -> bool:
        return self.error <= tolerance


def check_gradients(network: Network, X, Y, h: float = STEP, per_sample: bool = False):
    """Compares backpropagation with central differences for W and b of every layer.

    With `per_sample`, X must be one sample and the analytic gradient comes from
    `Network.backward_sample`; otherwise from the batch form `Network.gradients`."""
    if per_sample:
        grads = network.backward_sample(X, Y)
        X, Y = np.atleast_2d(X), np.atleast_2d(Y)
    else:
        _, grads = network.gradients(X, Y)

    def loss() -> float:
        return network.loss(X, Y)

    checks = []
    for i in range(network.depth):
        for name, param, analytic in (
            ("W", network.weights[i], grads.weights[i]),
            ("b", network.biases[i], grads.biases[i]),
        ):
            numerical = numerical_gradient(loss, param, h)
            checks.append(LayerCheck(i + 1, name, param.shape, analytic, numerical))
    return checks
