"""Loss functions, averaged over the samples of a batch, and their gradients.

The rows of `a` (outputs) and `y` (targets) are samples. Every loss is a mean over the n rows of a sum
over the output units, so that a batch of one sample gives the loss of that sample:

    mse   L = 1/(2n) sum_i sum_k (a_ik - y_ik)^2
    bce   L = -1/n  sum_i sum_k [y_ik log a_ik + (1 - y_ik) log(1 - a_ik)]
    ce    L = -1/n  sum_i sum_k y_ik log a_ik

The binary cross-entropy matches what scikit-learn minimises for a multilabel `MLPClassifier`, and the
cross-entropy what it minimises for a multiclass one, which is what makes the comparison of
`neuralnet.compare` possible weight for weight.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from collections.abc import Callable

EPS = np.finfo(float).eps


def _clip(a: np.ndarray) -> np.ndarray:
    return np.clip(a, EPS, 1.0 - EPS)


def _mse(a: np.ndarray, y: np.ndarray) -> float:
    return float(((a - y) ** 2).sum() / (2 * a.shape[0]))


def _mse_gradient(a: np.ndarray, y: np.ndarray) -> np.ndarray:
    return (a - y) / a.shape[0]


def _bce(a: np.ndarray, y: np.ndarray) -> float:
    a = _clip(a)
    return float(-(y * np.log(a) + (1 - y) * np.log(1 - a)).sum() / a.shape[0])


def _bce_gradient(a: np.ndarray, y: np.ndarray) -> np.ndarray:
    a = _clip(a)
    return (a - y) / (a * (1 - a)) / a.shape[0]


def _ce(a: np.ndarray, y: np.ndarray) -> float:
    return float(-(y * np.log(_clip(a))).sum() / a.shape[0])


def _ce_gradient(a: np.ndarray, y: np.ndarray) -> np.ndarray:
    return -y / _clip(a) / a.shape[0]


@dataclass(frozen=True)
class Loss:
    """A loss L(a, y), its gradient dL/da, and the output activation whose pairing simplifies it."""

    name: str
    value: Callable[[np.ndarray, np.ndarray], float]
    gradient: Callable[[np.ndarray, np.ndarray], np.ndarray]
    formula: str
    # With this output activation, dL/dz of the output layer is (a - y) / n.
    canonical_output: str | None = None


LOSSES: dict[str, Loss] = {
    "mse": Loss("mse", _mse, _mse_gradient, "1/(2n) sum (a - y)^2", "identity"),
    "bce": Loss("bce", _bce, _bce_gradient, "-1/n sum [y log a + (1-y) log(1-a)]", "sigmoid"),
    "ce": Loss("ce", _ce, _ce_gradient, "-1/n sum y log a", "softmax"),
}


def get_loss(name: str) -> Loss:
    try:
        return LOSSES[name]
    except KeyError:
        names = ", ".join(LOSSES)
        raise ValueError(f"unknown loss {name!r}; choose one of {names}") from None


def output_delta(
    loss: Loss, derivative: Callable[[np.ndarray], np.ndarray] | None, output: str, z, a, y
) -> np.ndarray:
    """dL/dz of the output layer: (a - y) / n for a canonical pair, dL/da * f'(z) otherwise."""
    if loss.canonical_output == output:
        return (a - y) / a.shape[0]
    if output == "softmax":
        raise ValueError("the softmax output layer needs the cross-entropy loss 'ce'")
    assert derivative is not None
    return loss.gradient(a, y) * derivative(z)
