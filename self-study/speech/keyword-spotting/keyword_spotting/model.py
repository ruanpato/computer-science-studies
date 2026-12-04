"""The spotter: a recipe of MFCCs, a scaler and the network of ../../../artificial-intelligence/neural-networks."""

import json
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

from keyword_spotting.clips import Clip, Task, fit
from keyword_spotting.mfccs import Recipe, Scaler
from keyword_spotting.siblings import neuralnet


class ModelError(ValueError):
    """A file that is not a saved spotter; the message says what to do."""


@dataclass(frozen=True)
class Settings:
    """How the network is trained: gradient descent with momentum on mini-batches, shuffled in each epoch."""

    hidden: tuple[int, ...] = (128,)
    epochs: int = 20
    learning_rate: float = 0.01
    momentum: float = 0.9
    batch_size: int = 64
    seed: int = 1


@dataclass
class Curve:
    """What happened in each epoch, and the epoch whose network was kept."""

    losses: list[float] = field(default_factory=list)  # on the training set
    accuracies: list[float] = field(default_factory=list)  # on the validation speakers
    best: int = 0


def flat(matrices: np.ndarray) -> np.ndarray:
    return matrices.reshape(matrices.shape[0], -1)


def train(
    matrices: np.ndarray,
    labels: np.ndarray,
    validation: np.ndarray,
    validation_labels: np.ndarray,
    classes: int,
    settings: Settings,
    progress: Callable[[str], None] | None = None,
) -> tuple[neuralnet.Network, Curve]:
    """The network of the epoch with the best accuracy on the validation speakers; both sets come standardised."""
    x, held = flat(matrices), flat(validation)
    network = neuralnet.Network(
        [x.shape[1], *settings.hidden, classes],
        hidden="relu",
        output="softmax",
        seed=settings.seed,
    )
    curve = Curve()
    kept = [network.copy()]

    def after(epoch: int, current: neuralnet.Network, history) -> None:
        accuracy = neuralnet.accuracy(current, held, validation_labels)
        if not curve.accuracies or accuracy > max(curve.accuracies):
            curve.best, kept[0] = epoch, current.copy()
        curve.losses.append(history.last)
        curve.accuracies.append(accuracy)
        if progress:
            progress(
                f"epoch {epoch}: loss {history.last:.3f}, validation {accuracy:.1%}"
            )

    neuralnet.train(
        network,
        x,
        neuralnet.one_hot(labels, classes),
        epochs=settings.epochs,
        learning_rate=settings.learning_rate,
        momentum=settings.momentum,
        batch_size=settings.batch_size,
        shuffle=True,
        seed=settings.seed,
        callback=after,
    )
    return kept[0], curve


@dataclass(frozen=True)
class Spotter:
    task: Task
    recipe: Recipe
    scaler: Scaler
    network: neuralnet.Network
    source: str  # what it was trained on, "whistles" or "speech"

    def probabilities(self, samples: np.ndarray) -> np.ndarray:
        """The probability of each class for one sound of any length, of which `fit` takes one second."""
        return self.of_matrices(self.recipe.matrix(fit(samples))[None])[0]

    def of_matrices(self, matrices: np.ndarray) -> np.ndarray:
        return self.network.forward(flat(self.scaler.apply(matrices)))

    def predict(self, clips: Sequence[Clip]) -> np.ndarray:
        return self.of_matrices(self.recipe.matrices(clips)).argmax(axis=1)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        content = {
            "source": self.source,
            "commands": self.task.commands,
            "recipe": asdict(self.recipe),
            "mean": self.scaler.mean.tolist(),
            "std": self.scaler.std.tolist(),
            "network": self.network.to_dict(),
        }
        path.write_text(json.dumps(content) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "Spotter":
        if not path.is_file():
            raise ModelError(
                f"{path}: no such model. Train one first: python -m keyword_spotting train"
            )
        try:
            content = json.loads(path.read_text(encoding="utf-8"))
            return cls(
                Task(tuple(content["commands"])),
                Recipe(**content["recipe"]),
                Scaler(np.array(content["mean"]), np.array(content["std"])),
                neuralnet.Network.from_dict(content["network"]),
                content["source"],
            )
        except (ValueError, KeyError, TypeError) as error:
            raise ModelError(
                f"{path}: not a model saved by this program. Train it again: "
                "python -m keyword_spotting train"
            ) from error
