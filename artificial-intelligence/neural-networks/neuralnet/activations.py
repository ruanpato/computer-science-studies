"""Activation functions and their derivatives, both written in terms of the pre-activation z.

Each activation is an `Activation` with `value(z)` and `derivative(z)`. The softmax is the exception: its
derivative is a Jacobian, so it is only offered as an output layer paired with the cross-entropy loss,
where the product of the two collapses to `a - y` (see `neuralnet.losses`).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from collections.abc import Callable


def sigmoid(z: np.ndarray) -> np.ndarray:
    """The logistic function 1 / (1 + e^-z), computed without overflow for large |z|."""
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    positive = z >= 0
    out[positive] = 1.0 / (1.0 + np.exp(-z[positive]))
    ez = np.exp(z[~positive])
    out[~positive] = ez / (1.0 + ez)
    return out


def softmax(z: np.ndarray) -> np.ndarray:
    """exp(z_k) / sum_j exp(z_j) along the last axis, shifted by the maximum to avoid overflow."""
    z = np.asarray(z, dtype=float)
    shifted = np.exp(z - z.max(axis=-1, keepdims=True))
    return shifted / shifted.sum(axis=-1, keepdims=True)


def _sigmoid_derivative(z: np.ndarray) -> np.ndarray:
    s = sigmoid(z)
    return s * (1.0 - s)


def _tanh_derivative(z: np.ndarray) -> np.ndarray:
    return 1.0 - np.tanh(z) ** 2


def _relu(z: np.ndarray) -> np.ndarray:
    return np.maximum(z, 0.0)


def _relu_derivative(z: np.ndarray) -> np.ndarray:
    return (np.asarray(z) > 0).astype(float)


def _identity(z: np.ndarray) -> np.ndarray:
    return np.asarray(z, dtype=float)


def _ones(z: np.ndarray) -> np.ndarray:
    return np.ones_like(np.asarray(z, dtype=float))


def _softmax_derivative(z: np.ndarray) -> np.ndarray:
    raise TypeError("the softmax has a Jacobian, not an element-wise derivative; pair it with 'ce'")


@dataclass(frozen=True)
class Activation:
    """An activation function f, its derivative f' and the formula that names it."""

    name: str
    value: Callable[[np.ndarray], np.ndarray]
    derivative: Callable[[np.ndarray], np.ndarray]
    formula: str
    hidden: bool = True  # whether it may be used in a hidden layer


ACTIVATIONS: dict[str, Activation] = {
    "sigmoid": Activation("sigmoid", sigmoid, _sigmoid_derivative, "1 / (1 + e^-z)"),
    "tanh": Activation("tanh", np.tanh, _tanh_derivative, "tanh(z)"),
    "relu": Activation("relu", _relu, _relu_derivative, "max(0, z)"),
    "identity": Activation("identity", _identity, _ones, "z"),
    "softmax": Activation(
        "softmax", softmax, _softmax_derivative, "e^z_k / sum_j e^z_j", hidden=False
    ),
}


def get_activation(name: str) -> Activation:
    try:
        return ACTIVATIONS[name]
    except KeyError:
        names = ", ".join(ACTIVATIONS)
        raise ValueError(f"unknown activation {name!r}; choose one of {names}") from None
