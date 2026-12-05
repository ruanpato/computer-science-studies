"""The models that learn the tasks: the transformer of this track, with or without positions, and a recurrent network."""

from dataclasses import dataclass

import torch
from torch import Tensor, nn
from transformer.model import Config, Transformer
from transformer.training import Run, Settings, fit

from seqtasks.tasks import IGNORED, Task, batches, sample, targets_of

KINDS = ("learned", "sinusoidal", "none", "recurrent")


@dataclass(frozen=True)
class Size:
    width: int = 64
    heads: int = 4
    layers: int = 2
    steps: int = 1500
    batch: int = 64
    rate: float = 3e-3


SIZES = {
    "copy": Size(),
    "reverse": Size(),
    "add": Size(steps=3000, rate=1.5e-3),
}
# For the shorter inputs of tasks.SMALL.
SMALL_SIZES = {
    "copy": Size(steps=400),
    "reverse": Size(steps=600),
    "add": Size(steps=1000),
}


class Recurrent(nn.Module):
    """A gated recurrent network (GRU) of PyTorch. It reads one id at a time and keeps all that it remembers in one vector
    per layer, so it has no maps and no positions."""

    def __init__(self, vocabulary: int, width: int, layers: int, seed: int = 0) -> None:
        super().__init__()
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(seed)
            self.embedding = nn.Embedding(vocabulary, width)
            self.memory = nn.GRU(width, width, layers, batch_first=True)
            self.scores = nn.Linear(width, vocabulary)

    @property
    def parameters_count(self) -> int:
        return sum(weight.numel() for weight in self.parameters())

    def forward(self, ids: Tensor) -> Tensor:
        return self.scores(self.memory(self.embedding(ids))[0])


Model = Transformer | Recurrent


def build(task: Task, kind: str, size: Size, seed: int = 0) -> Model:
    if kind == "recurrent":
        return Recurrent(len(task.symbols), size.width, size.layers, seed)
    config = Config(
        len(task.symbols),
        task.context,
        size.width,
        size.heads,
        size.layers,
        positions=kind,
    )
    return Transformer(config, seed)


def settings_of(size: Size, seed: int, threads: int, every: int = 50) -> Settings:
    return Settings(
        size.steps, size.batch, size.rate, every=every, seed=seed, threads=threads
    )


@torch.no_grad()
def right(model: Model, task: Task, length: int, count: int, seed: int = 1) -> Tensor:
    """Whether each of some test examples is answered without a mistake. The answer that the model writes by itself, always
    taking the best id, is right exactly when, after each beginning of the right answer, the best id is the right one; so
    one pass over the whole example is enough."""
    generator = torch.Generator().manual_seed(1000 * seed + length)
    rows = sample(task, length, count, generator, testing=True)
    ids, targets = targets_of(task, rows)
    best = model(ids).argmax(dim=-1)
    return ((best == targets) | (targets == IGNORED)).all(dim=1)


def accuracy(model: Model, task: Task, lengths: range, count: int = 500) -> list[float]:
    return [right(model, task, n, count).float().mean().item() for n in lengths]


@torch.no_grad()
def answer(model: Model, task: Task, ids: list[int], most: int) -> list[int]:
    """What the model writes after a question, with the best id at each step, up to the last sign."""
    written: list[int] = []
    while len(written) < most and task.stop not in written:
        if len(ids) + len(written) > task.context:
            break
        written.append(int(model(torch.tensor([ids + written]))[0, -1].argmax()))
    return written


def trained(
    task: Task,
    kind: str,
    size: Size,
    seed: int = 0,
    threads: int = 1,
    every: int = 50,
    **watch,
) -> tuple[Model, Run]:
    """A model that learned a task. `watch` has the measure and the report of the training."""
    model = build(task, kind, size, seed)
    settings = settings_of(size, seed, threads, every)
    return model, fit(model, batches(task, size.batch), settings, **watch)
