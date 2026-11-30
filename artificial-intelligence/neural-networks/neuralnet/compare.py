"""The same network trained here and by scikit-learn's `MLPClassifier`, weight for weight.

Both start from the weights of a `Network`, take the same gradient steps with the 'sgd' solver
(constant learning rate, no regularisation, no shuffling, classical momentum) and are compared after
every epoch. Two outputs with a sigmoid each are a multilabel problem for scikit-learn, which then uses a
logistic output layer and the binary cross-entropy; more than two classes with a softmax use the
cross-entropy. A hidden sigmoid is called 'logistic' there.
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass, field

import numpy as np

from neuralnet.network import Network
from neuralnet.training import train

SKLEARN_ACTIVATION = {"sigmoid": "logistic", "tanh": "tanh", "relu": "relu", "identity": "identity"}


@dataclass
class Comparison:
    """After each epoch: the largest |difference| between the weights, and both losses."""

    max_weight_difference: list[float] = field(default_factory=list)
    ours_loss: list[float] = field(default_factory=list)
    library_loss: list[float] = field(default_factory=list)
    ours: Network | None = None
    library: object | None = None

    @property
    def worst(self) -> float:
        return max(self.max_weight_difference, default=0.0)


def library_targets(network: Network, Y: np.ndarray) -> np.ndarray:
    """One-hot rows for scikit-learn: an indicator matrix (multilabel) for sigmoid outputs, and
    class numbers for a softmax output."""
    if network.output.name == "softmax":
        return Y.argmax(axis=1)
    return Y.astype(int)


def compare_with_sklearn(
    network: Network,
    X,
    Y,
    epochs: int = 20,
    learning_rate: float = 0.5,
    momentum: float = 0.0,
    batch_size: int | None = None,
) -> Comparison:
    """Trains a copy of `network` and an `MLPClassifier` started from the same weights."""
    from sklearn.exceptions import ConvergenceWarning
    from sklearn.neural_network import MLPClassifier

    if network.output.name not in ("sigmoid", "softmax"):
        raise ValueError("scikit-learn classifiers end in a sigmoid or a softmax")
    if network.output.name == "sigmoid" and network.sizes[-1] < 2:
        raise ValueError(
            "use two sigmoid outputs or more, so that scikit-learn sees a multilabel task"
        )
    X = np.asarray(X, dtype=float)
    Y = np.asarray(Y, dtype=float)
    target = library_targets(network, Y)
    n = len(X)
    model = MLPClassifier(
        hidden_layer_sizes=tuple(network.sizes[1:-1]),
        activation=SKLEARN_ACTIVATION[network.hidden.name],
        solver="sgd",
        alpha=0.0,
        batch_size=batch_size or n,
        learning_rate="constant",
        learning_rate_init=learning_rate,
        momentum=momentum,
        nesterovs_momentum=False,
        shuffle=False,
        max_iter=1,
        random_state=0,
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        # One call builds the layers; then the weights are replaced with ours and training starts over.
        classes = np.unique(target) if target.ndim == 1 else np.arange(target.shape[1])
        model.partial_fit(X, target, classes=classes)
        model.coefs_ = [w.copy() for w in network.weights]
        model.intercepts_ = [b.copy() for b in network.biases]
        model.loss_curve_ = []
        del model._optimizer

        ours = network.copy()
        result = Comparison(ours=ours, library=model)

        def record(epoch: int, net: Network, history) -> None:
            model.partial_fit(X, target)
            diffs = [
                np.abs(a - b).max()
                for a, b in zip(
                    net.parameters(),
                    [p for pair in zip(model.coefs_, model.intercepts_, strict=True) for p in pair],
                    strict=True,
                )
            ]
            result.max_weight_difference.append(float(max(diffs)))
            result.ours_loss.append(history.batch_losses[-1])
            result.library_loss.append(float(model.loss_curve_[-1]))

        train(ours, X, Y, epochs, learning_rate, momentum, batch_size, callback=record)
    return result
