"""A multilayer perceptron: forward computation and backpropagation, for one sample and for batches.

Layer l (1 to L) has a weight matrix W[l] of shape (units of layer l-1, units of layer l) and a bias
vector b[l]. With the samples as the rows of A[0] = X:

    Z[l] = A[l-1] W[l] + b[l]        A[l] = f_l(Z[l])

For one sample written as a column vector this is z[l] = W[l]^T a[l-1] + b[l]. The shapes are those of
scikit-learn's `coefs_` and `intercepts_`, so weights can be copied between the two.

    from neuralnet import Network
    net = Network([4, 3, 2], hidden="sigmoid", output="sigmoid", seed=1)
    loss, grads = net.gradients(X, Y)
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from neuralnet.activations import get_activation
from neuralnet.losses import get_loss, output_delta

DEFAULT_LOSS = {"sigmoid": "bce", "softmax": "ce", "identity": "mse"}


@dataclass
class Gradients:
    """dL/dW[l] and dL/db[l] for every layer, in the shapes of the weights and biases."""

    weights: list[np.ndarray]
    biases: list[np.ndarray]

    def flat(self) -> np.ndarray:
        """Every derivative in one vector, in the order of `Network.parameters()`."""
        parts = []
        for w, b in zip(self.weights, self.biases, strict=True):
            parts += [w.ravel(), b.ravel()]
        return np.concatenate(parts)


@dataclass
class Trace:
    """What the forward pass computed: Z[l] for each layer and A[l], with A[0] the input."""

    z: list[np.ndarray]
    a: list[np.ndarray]

    @property
    def output(self) -> np.ndarray:
        return self.a[-1]


class Network:
    """A fully connected feed-forward network with one activation for the hidden layers and one for
    the output layer. `sizes` lists the units of every layer, the input first: [4, 3, 2]."""

    def __init__(
        self,
        sizes,
        hidden: str = "sigmoid",
        output: str = "sigmoid",
        loss: str | None = None,
        seed: int = 0,
        weights=None,
        biases=None,
    ) -> None:
        self.sizes = [int(n) for n in sizes]
        if len(self.sizes) < 2 or min(self.sizes) < 1:
            raise ValueError(
                "a network needs an input and an output layer, each with a unit or more"
            )
        self.hidden = get_activation(hidden)
        if not self.hidden.hidden:
            raise ValueError(f"{hidden} can only be used in the output layer")
        self.output = get_activation(output)
        self.loss_fn = get_loss(loss or DEFAULT_LOSS.get(output, "mse"))
        if output == "softmax" and self.loss_fn.name != "ce":
            raise ValueError("the softmax output layer needs the cross-entropy loss 'ce'")
        if weights is None:
            weights, biases = self.initial_parameters(seed)
        self.weights = [np.array(w, dtype=float) for w in weights]
        self.biases = [np.array(b, dtype=float).reshape(-1) for b in biases]
        for layer, (w, b) in enumerate(zip(self.weights, self.biases, strict=True), start=1):
            expected = (self.sizes[layer - 1], self.sizes[layer])
            if w.shape != expected or b.shape != (expected[1],):
                raise ValueError(f"layer {layer}: W must be {expected} and b ({expected[1]},)")

    def initial_parameters(self, seed: int) -> tuple[list[np.ndarray], list[np.ndarray]]:
        """Glorot's uniform initialisation: U(-r, r) with r = sqrt(k / (fan_in + fan_out)), where k is 2
        for a sigmoid network and 6 otherwise (the rule scikit-learn applies too)."""
        rng = np.random.default_rng(seed)
        factor = 2.0 if self.hidden.name == "sigmoid" else 6.0
        weights, biases = [], []
        for fan_in, fan_out in zip(self.sizes, self.sizes[1:], strict=False):
            bound = np.sqrt(factor / (fan_in + fan_out))
            weights.append(rng.uniform(-bound, bound, (fan_in, fan_out)))
            biases.append(rng.uniform(-bound, bound, fan_out))
        return weights, biases

    @property
    def depth(self) -> int:
        """The number of layers with weights."""
        return len(self.weights)

    @property
    def parameter_count(self) -> int:
        return sum(w.size + b.size for w, b in zip(self.weights, self.biases, strict=True))

    def activation(self, layer: int):
        """The activation of layer `layer`, counting from 1."""
        return self.output if layer == self.depth else self.hidden

    def parameters(self) -> list[np.ndarray]:
        """W[1], b[1], W[2], b[2], ...: the arrays themselves, so that changing them changes the network."""
        out = []
        for w, b in zip(self.weights, self.biases, strict=True):
            out += [w, b]
        return out

    # Forward computation

    def forward_trace(self, X) -> Trace:
        """Z[l] and A[l] for every layer, for a batch whose rows are samples."""
        a = np.atleast_2d(np.asarray(X, dtype=float))
        if a.shape[1] != self.sizes[0]:
            raise ValueError(f"the network expects {self.sizes[0]} inputs, not {a.shape[1]}")
        zs, activations = [], [a]
        for layer, (w, b) in enumerate(zip(self.weights, self.biases, strict=True), start=1):
            z = activations[-1] @ w + b
            zs.append(z)
            activations.append(self.activation(layer).value(z))
        return Trace(zs, activations)

    def forward(self, X) -> np.ndarray:
        return self.forward_trace(X).output

    def loss(self, X, Y) -> float:
        output = self.forward(X)
        return self.loss_fn.value(output, self._targets(Y, output))

    def predict(self, X) -> np.ndarray:
        """The class of each sample: the unit with the largest output, or output >= 0.5 for one unit."""
        out = self.forward(X)
        if out.shape[1] == 1:
            return (out[:, 0] >= 0.5).astype(int)
        return out.argmax(axis=1)

    # Backpropagation

    def backward_sample(self, x, y) -> Gradients:
        """Backpropagation for one sample, with column vectors and outer products:

        delta[L] = dL/dz[L]                         (a - y for a canonical output and loss)
        delta[l] = (W[l+1] delta[l+1]) * f'(z[l])
        dL/dW[l] = a[l-1] delta[l]^T,  dL/db[l] = delta[l]
        """
        x = np.asarray(x, dtype=float).reshape(-1)
        y = np.asarray(y, dtype=float).reshape(-1)
        zs, activations = [], [x]
        for layer, (w, b) in enumerate(zip(self.weights, self.biases, strict=True), start=1):
            z = w.T @ activations[-1] + b
            zs.append(z)
            activations.append(self.activation(layer).value(z))
        delta = self._output_delta(zs[-1][None, :], activations[-1][None, :], y[None, :])[0]
        dw: list[np.ndarray] = [np.empty(0)] * self.depth
        db: list[np.ndarray] = [np.empty(0)] * self.depth
        for i in reversed(range(self.depth)):
            dw[i] = np.outer(activations[i], delta)
            db[i] = delta.copy()
            if i > 0:
                delta = (self.weights[i] @ delta) * self.hidden.derivative(zs[i - 1])
        return Gradients(dw, db)

    def gradients(self, X, Y) -> tuple[float, Gradients]:
        """The loss of a batch and its gradient, with the samples as rows of matrices:

        Delta[L] = dL/dZ[L]                           ((A - Y) / n for a canonical output and loss)
        Delta[l] = (Delta[l+1] W[l+1]^T) * f'(Z[l])
        dL/dW[l] = A[l-1]^T Delta[l],  dL/db[l] = column sums of Delta[l]
        """
        trace = self.forward_trace(X)
        Y = self._targets(Y, trace.output)
        loss = self.loss_fn.value(trace.output, Y)
        delta = self._output_delta(trace.z[-1], trace.output, Y)
        dw: list[np.ndarray] = [np.empty(0)] * self.depth
        db: list[np.ndarray] = [np.empty(0)] * self.depth
        for i in reversed(range(self.depth)):
            dw[i] = trace.a[i].T @ delta
            db[i] = delta.sum(axis=0)
            if i > 0:
                delta = (delta @ self.weights[i].T) * self.hidden.derivative(trace.z[i - 1])
        return loss, Gradients(dw, db)

    def _output_delta(self, z, a, y) -> np.ndarray:
        derivative = None if self.output.name == "softmax" else self.output.derivative
        return output_delta(self.loss_fn, derivative, self.output.name, z, a, y)

    def _targets(self, Y, output: np.ndarray) -> np.ndarray:
        """The targets in the shape of the output: a vector is either one label per sample (one output
        unit) or the targets of a single sample."""
        Y = np.asarray(Y, dtype=float)
        if Y.ndim == 1 and Y.size == output.size:
            Y = Y.reshape(output.shape)
        if Y.shape != output.shape:
            raise ValueError(f"the targets must have shape {output.shape}, not {Y.shape}")
        return Y

    # Copies and files

    def copy(self) -> Network:
        return Network(
            self.sizes,
            self.hidden.name,
            self.output.name,
            self.loss_fn.name,
            weights=[w.copy() for w in self.weights],
            biases=[b.copy() for b in self.biases],
        )

    def to_dict(self) -> dict:
        return {
            "sizes": self.sizes,
            "hidden": self.hidden.name,
            "output": self.output.name,
            "loss": self.loss_fn.name,
            "weights": [w.tolist() for w in self.weights],
            "biases": [b.tolist() for b in self.biases],
        }

    @classmethod
    def from_dict(cls, data: dict) -> Network:
        return cls(
            data["sizes"],
            data["hidden"],
            data["output"],
            data["loss"],
            weights=data["weights"],
            biases=data["biases"],
        )

    def save(self, path) -> None:
        """Writes the network as JSON: the layer sizes, the activations, the loss and the parameters."""
        Path(path).write_text(json.dumps(self.to_dict()) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path) -> Network:
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    def __repr__(self) -> str:
        shape = "-".join(map(str, self.sizes))
        return (
            f"Network({shape}, hidden={self.hidden.name}, output={self.output.name}, "
            f"loss={self.loss_fn.name})"
        )


def one_hot(labels, classes: int) -> np.ndarray:
    """Turns class numbers 0..classes-1 into rows with a single 1."""
    labels = np.asarray(labels, dtype=int)
    out = np.zeros((labels.size, classes))
    out[np.arange(labels.size), labels] = 1.0
    return out


def accuracy(network: Network, X, labels) -> float:
    return float((network.predict(X) == np.asarray(labels)).mean())
