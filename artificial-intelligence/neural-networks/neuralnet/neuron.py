"""A single neuron with a sigmoid activation, trained by gradient descent.

    a = sigmoid(w . x + b)

This is the first step of the sequence and also logistic regression: with the binary cross-entropy the
gradient is X^T (a - y) / n for the weights and the mean of (a - y) for the bias.

    from neuralnet import Neuron
    neuron = Neuron.random(2, seed=7)
    history = neuron.train(X, y, epochs=100, learning_rate=0.5)
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

from neuralnet.activations import sigmoid
from neuralnet.losses import get_loss

if TYPE_CHECKING:
    from collections.abc import Callable


class Neuron:
    """Weights w (one per input), a bias b and the sigmoid. The loss is 'bce' or 'mse'."""

    def __init__(self, weights, bias: float = 0.0, loss: str = "bce") -> None:
        self.weights = np.array(weights, dtype=float).reshape(-1)
        self.bias = float(bias)
        if loss not in ("bce", "mse"):
            raise ValueError("a neuron learns with 'bce' or 'mse'")
        self.loss_name = loss

    @classmethod
    def random(cls, n_inputs: int, seed: int = 0, loss: str = "bce") -> Neuron:
        """Weights drawn uniformly from [-1, 1] and a bias of zero."""
        rng = np.random.default_rng(seed)
        return cls(rng.uniform(-1.0, 1.0, n_inputs), 0.0, loss)

    def pre_activation(self, x) -> np.ndarray:
        """z = w . x + b, for one sample (a vector) or for each row of a matrix."""
        return np.asarray(x, dtype=float) @ self.weights + self.bias

    def forward(self, x) -> np.ndarray:
        """a = sigmoid(z): the probability that the sample belongs to class 1."""
        return sigmoid(self.pre_activation(x))

    def predict(self, x) -> np.ndarray:
        return (self.forward(x) >= 0.5).astype(int)

    def loss(self, X, y) -> float:
        a = self.forward(np.atleast_2d(X)).reshape(-1, 1)
        return get_loss(self.loss_name).value(a, np.asarray(y, dtype=float).reshape(-1, 1))

    def gradients(self, X, y) -> tuple[np.ndarray, float]:
        """dL/dw and dL/db, averaged over the rows of X."""
        X = np.atleast_2d(np.asarray(X, dtype=float))
        y = np.asarray(y, dtype=float).reshape(-1)
        a = self.forward(X)
        # dL/dz: (a - y) / n for the cross-entropy; the squared error keeps the factor a (1 - a).
        delta = (a - y) / len(y)
        if self.loss_name == "mse":
            delta = delta * a * (1 - a)
        return X.T @ delta, float(delta.sum())

    def step(self, X, y, learning_rate: float) -> None:
        """One step of gradient descent: w <- w - eta dL/dw, b <- b - eta dL/db."""
        dw, db = self.gradients(X, y)
        self.weights -= learning_rate * dw
        self.bias -= learning_rate * db

    def train(
        self,
        X,
        y,
        epochs: int,
        learning_rate: float,
        callback: Callable[[int, Neuron], None] | None = None,
    ) -> list[float]:
        """Full-batch gradient descent. Returns the loss before training and after each epoch."""
        history = [self.loss(X, y)]
        for epoch in range(1, epochs + 1):
            self.step(X, y, learning_rate)
            history.append(self.loss(X, y))
            if callback:
                callback(epoch, self)
        return history
