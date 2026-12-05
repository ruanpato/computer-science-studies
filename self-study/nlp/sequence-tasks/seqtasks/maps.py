"""Where the trained model looks while it answers, and what it loses when one head is switched off."""

import copy
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import torch
from torch import Tensor
from transformer.model import Transformer

from seqtasks.models import right
from seqtasks.tasks import Task, sample


@dataclass(frozen=True)
class Head:
    layer: int
    head: int

    def __str__(self) -> str:
        return f"layer {self.layer + 1}, head {self.head + 1}"


def needed(task: Task, length: int) -> list[tuple[int, list[int]]]:
    """For each position that writes a symbol of the answer, the positions of the input that decide it. The first symbol is
    written at the sign that asks. In an addition they are the two digits of the same place; the carry is not counted, and
    the last digit of the sum, which is only a carry, has none."""
    asks = task.inputs * (length + 1) - 1
    if task.name == "copy":
        return [(asks + i, [i]) for i in range(length)]
    if task.name == "reverse":
        return [(asks + i, [length - 1 - i]) for i in range(length)]
    return [(asks + i, [length - 1 - i, 2 * length - i]) for i in range(length)]


def shares(model: Transformer, task: Task, length: int, count: int = 100) -> np.ndarray:
    """For each layer, head and symbol of the answer, how much of what the answering position takes comes from the positions
    that it needs: the mean over some test examples."""
    generator = torch.Generator().manual_seed(length)
    maps = model.attention_maps(
        sample(task, length, count, generator, testing=True)[:, :-1]
    )
    found = torch.stack(
        [maps[:, :, :, row, some].sum(-1) for row, some in needed(task, length)], dim=-1
    )
    return found.mean(dim=1).numpy()


def best_head(model: Transformer, task: Task, length: int) -> tuple[Head, float]:
    """The head that looks the most at the positions needed, on average over the symbols of the answer."""
    found = shares(model, task, length).mean(axis=-1)
    layer, head = np.unravel_index(int(np.argmax(found)), found.shape)
    return Head(int(layer), int(head)), float(found[layer, head])


def without(model: Transformer, gone: Head) -> Transformer:
    """The same model with one head switched off: its columns of the matrix that joins the heads are zero, so that nothing of
    what it takes goes on."""
    changed = copy.deepcopy(model)
    size = model.config.width // model.config.heads
    with torch.no_grad():
        joined = changed.blocks[gone.layer].attention.output.weight
        joined[:, gone.head * size : (gone.head + 1) * size] = 0
    return changed


def accuracy_without_each(
    model: Transformer, task: Task, length: int
) -> dict[Head, float]:
    """The share of test examples that the model still answers without each of its heads."""
    return {
        (head := Head(layer, number)): right(without(model, head), task, length, 300)
        .float()
        .mean()
        .item()
        for layer in range(model.config.layers)
        for number in range(model.config.heads)
    }


def film(
    example: Tensor, every: int, show: Callable[[int, np.ndarray], None]
) -> Callable[[Transformer], float]:
    """A measure for the training that shows the maps of one example each time it is called, which is every so many steps."""
    step = 0

    def measure(model: Transformer) -> float:
        nonlocal step
        step += every
        show(step, model.attention_maps(example[None, :-1])[:, 0].numpy())
        return -step  # the last weights are the ones to keep

    return measure
