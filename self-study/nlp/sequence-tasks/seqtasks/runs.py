"""The trained models of build/, one file for each task and kind of model."""

from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path

import torch
from transformer.training import Run

from seqtasks.models import SIZES, Model, Size, build, trained
from seqtasks.tasks import TASKS

BUILD = Path(__file__).resolve().parents[1] / "build"


def path_of(task: str, kind: str) -> Path:
    return BUILD / f"{task}-{kind}.pt"


def save(task: str, kind: str, size: Size, model: Model, run: Run) -> Path:
    path = path_of(task, kind)
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {"size": asdict(size), "weights": model.state_dict(), "run": asdict(run)}, path
    )
    return path


def load(task: str, kind: str) -> tuple[Model, Run]:
    saved = torch.load(path_of(task, kind), weights_only=True)
    model = build(TASKS[task], kind, Size(**saved["size"]))
    model.load_state_dict(saved["weights"])
    model.eval()
    return model, Run(**saved["run"])


def open_model(
    task: str, kind: str, threads: int, say: Callable[[str], None]
) -> tuple[Model, Run]:
    """The saved model, or one trained and saved now."""
    if path_of(task, kind).is_file():
        return load(task, kind)
    size = SIZES[task]
    say(f"Training {task}, {kind}: {size.steps:,} steps, a minute or two.")
    model, run = trained(TASKS[task], kind, size, threads=threads)
    save(task, kind, size, model, run)
    return model, run
