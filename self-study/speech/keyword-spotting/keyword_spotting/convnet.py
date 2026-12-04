"""Two networks in PyTorch: the small convolutional one that the network from scratch is compared with, and a twin
of the network from scratch, with the same weights, which shows that both compute and learn the same thing."""

from collections.abc import Callable

import numpy as np
import torch
from torch import nn

from keyword_spotting.model import Curve, Settings, flat
from keyword_spotting.siblings import neuralnet


def convolutional(shape: tuple[int, int], classes: int) -> nn.Sequential:
    """Two layers of small filters that slide over coefficients and frames, each followed by a maximum over 2 x 2.

    The same filter is used at every position, so a word is recognised a little earlier or later with the same
    weights, and the network has few of them.
    """
    rows, columns = shape
    return nn.Sequential(
        nn.Conv2d(1, 16, (3, 5), padding=(1, 2)),
        nn.ReLU(),
        nn.MaxPool2d(2),
        nn.Conv2d(16, 32, (3, 5), padding=(1, 2)),
        nn.ReLU(),
        nn.MaxPool2d(2),
        nn.Flatten(),
        nn.Dropout(0.3),
        nn.Linear(32 * (rows // 4) * (columns // 4), classes),
    )


def parameters(network: nn.Module) -> int:
    return sum(p.numel() for p in network.parameters())


def predict(network: nn.Module, matrices: np.ndarray) -> np.ndarray:
    network.eval()
    x = torch.from_numpy(np.asarray(matrices, dtype=np.float32))[:, None]
    with torch.inference_mode():
        return torch.cat([network(part) for part in x.split(512)]).argmax(1).numpy()


def train(
    matrices: np.ndarray,
    labels: np.ndarray,
    validation: np.ndarray,
    validation_labels: np.ndarray,
    classes: int,
    settings: Settings,
    progress: Callable[[str], None] | None = None,
) -> tuple[nn.Module, Curve]:
    """The convolutional network of the epoch with the best accuracy on the validation speakers, trained with Adam."""
    torch.manual_seed(settings.seed)
    network = convolutional(matrices.shape[1:], classes)
    optimizer = torch.optim.Adam(network.parameters(), lr=1e-3)
    x = torch.from_numpy(np.asarray(matrices, dtype=np.float32))[:, None]
    y = torch.from_numpy(np.asarray(labels))
    curve, kept = Curve(), {}
    for epoch in range(1, settings.epochs + 1):
        network.train()
        total = 0.0
        for rows in torch.randperm(len(x)).split(settings.batch_size):
            loss = nn.functional.cross_entropy(network(x[rows]), y[rows])
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total += float(loss.detach()) * len(rows)
        accuracy = float(np.mean(predict(network, validation) == validation_labels))
        if not curve.accuracies or accuracy > max(curve.accuracies):
            curve.best = epoch
            kept = {k: v.clone() for k, v in network.state_dict().items()}
        curve.losses.append(total / len(x))
        curve.accuracies.append(accuracy)
        if progress:
            progress(
                f"epoch {epoch}: loss {curve.losses[-1]:.3f}, validation {accuracy:.1%}"
            )
    network.load_state_dict(kept)
    return network, curve


def twin(network: neuralnet.Network) -> nn.Sequential:
    """The same layers and weights in PyTorch, in double precision."""
    layers: list[nn.Module] = []
    for w, b in zip(network.weights, network.biases, strict=True):
        layer = nn.Linear(*w.shape, dtype=torch.float64)
        with torch.no_grad():
            layer.weight.copy_(torch.from_numpy(w.T))
            layer.bias.copy_(torch.from_numpy(b))
        layers += [layer, nn.ReLU()]
    return nn.Sequential(*layers[:-1])


def train_twins(
    network: neuralnet.Network,
    matrices: np.ndarray,
    labels: np.ndarray,
    settings: Settings,
) -> tuple[float, float]:
    """Trains the network and its twin on the same batches: the largest differences of a probability and a weight.

    The network is changed in place. The momentum of PyTorch, v <- mu v + g and theta <- theta - eta v, gives the
    same steps as the one of `neuralnet`, v <- mu v - eta g and theta <- theta + v.
    """
    other = twin(network)
    optimizer = torch.optim.SGD(
        other.parameters(), lr=settings.learning_rate, momentum=settings.momentum
    )
    x = flat(matrices).astype(np.float64)
    y = neuralnet.one_hot(labels, network.sizes[-1])
    tx, ty = torch.from_numpy(x), torch.from_numpy(np.asarray(labels))
    own = neuralnet.SGD(settings.learning_rate, settings.momentum)
    for _ in range(settings.epochs):
        for start in range(0, len(x), settings.batch_size):
            rows = slice(start, start + settings.batch_size)
            _, gradients = network.gradients(x[rows], y[rows])
            own.step(network, gradients)
            optimizer.zero_grad()
            nn.functional.cross_entropy(other(tx[rows]), ty[rows]).backward()
            optimizer.step()
    with torch.inference_mode():
        outputs = torch.softmax(other(tx), dim=1).numpy()
    weights = [layer.weight.detach().numpy().T for layer in list(other)[::2]]
    return (
        float(np.abs(outputs - network.forward(x)).max()),
        max(
            float(np.abs(a - b).max())
            for a, b in zip(weights, network.weights, strict=True)
        ),
    )
