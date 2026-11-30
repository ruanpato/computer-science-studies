"""Gradient descent for a `Network`: full batch or mini-batches, with optional classical momentum.

    v <- mu v - eta g        theta <- theta + v

With mu = 0 this is plain gradient descent, theta <- theta - eta g. It is the same update as scikit-learn's
'sgd' solver with `nesterovs_momentum=False`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from collections.abc import Callable

    from neuralnet.network import Gradients, Network


class SGD:
    """Stochastic gradient descent with a learning rate eta and a momentum mu."""

    def __init__(self, learning_rate: float = 0.5, momentum: float = 0.0) -> None:
        if learning_rate <= 0:
            raise ValueError("the learning rate must be positive")
        if not 0 <= momentum < 1:
            raise ValueError("the momentum must be in [0, 1)")
        self.learning_rate = learning_rate
        self.momentum = momentum
        self.velocities: list[np.ndarray] | None = None

    def step(self, network: Network, gradients: Gradients) -> None:
        params = network.parameters()
        grads = []
        for w, b in zip(gradients.weights, gradients.biases, strict=True):
            grads += [w, b]
        if self.velocities is None:
            self.velocities = [np.zeros_like(p) for p in params]
        for param, grad, velocity in zip(params, grads, self.velocities, strict=True):
            velocity *= self.momentum
            velocity -= self.learning_rate * grad
            param += velocity


@dataclass
class History:
    """The loss over the whole training set before training (entry 0) and after each epoch, and the
    mean loss of the batches seen during each epoch (scikit-learn's `loss_curve_`)."""

    losses: list[float] = field(default_factory=list)
    batch_losses: list[float] = field(default_factory=list)

    @property
    def first(self) -> float:
        return self.losses[0]

    @property
    def last(self) -> float:
        return self.losses[-1]


def batches(n: int, batch_size: int | None, rng: np.random.Generator | None):
    """Index arrays that cover 0..n-1 once: in order, or shuffled when `rng` is given."""
    order = rng.permutation(n) if rng is not None else np.arange(n)
    size = n if not batch_size else batch_size
    for start in range(0, n, size):
        yield order[start : start + size]


def train(
    network: Network,
    X,
    Y,
    epochs: int,
    learning_rate: float = 0.5,
    momentum: float = 0.0,
    batch_size: int | None = None,
    shuffle: bool = False,
    seed: int = 0,
    callback: Callable[[int, Network, History], None] | None = None,
) -> History:
    """Trains `network` in place. `batch_size=None` uses the whole set in each step."""
    X = np.atleast_2d(np.asarray(X, dtype=float))
    Y = np.asarray(Y, dtype=float)
    Y = Y.reshape(-1, 1) if Y.ndim == 1 else Y
    optimizer = SGD(learning_rate, momentum)
    rng = np.random.default_rng(seed) if shuffle else None
    history = History([network.loss(X, Y)])
    for epoch in range(1, epochs + 1):
        total = 0.0
        for rows in batches(len(X), batch_size, rng):
            loss, grads = network.gradients(X[rows], Y[rows])
            total += loss * len(rows)
            optimizer.step(network, grads)
        history.batch_losses.append(total / len(X))
        history.losses.append(network.loss(X, Y))
        if callback:
            callback(epoch, network, history)
    return history
