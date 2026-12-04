"""Training with AdamW: batches drawn with a seed, a learning rate that rises and then falls, and the loss on held-out
text at fixed steps. The batches come from a function, so that another work can train the same model on its own data."""

import math
import time
from collections.abc import Callable
from dataclasses import dataclass, field

import torch
from torch import Tensor, nn

from transformer.model import Transformer, next_token_loss

Batch = tuple[
    Tensor, Tensor
]  # ids and targets, both (batch, t); a target -100 is ignored
Draw = Callable[[torch.Generator], Batch]


@dataclass(frozen=True)
class Settings:
    steps: int
    batch: int = 32
    rate: float = 3e-3  # the highest learning rate
    warmup: int = 20  # steps until the highest rate
    decay: float = 0.01  # weight decay, for the matrices only
    clip: float = 1.0  # the largest norm of a gradient
    every: int = 50  # steps between two measures
    seed: int = 0
    threads: int = 4


@dataclass
class Run:
    """What happened in a training. A point of the curve is the step, the mean loss of the batches since the point before
    and the loss on held-out text, or nan."""

    curve: list[tuple[int, float, float]] = field(default_factory=list)
    seconds: float = 0.0
    best: int = 0  # the step of the weights that were kept


def rate_at(step: int, settings: Settings) -> float:
    """The learning rate of a step counted from 0: a straight line up, then half a cosine down to a tenth of the top."""
    if step < settings.warmup:
        return settings.rate * (step + 1) / settings.warmup
    share = (step - settings.warmup) / max(1, settings.steps - settings.warmup)
    return settings.rate * (0.1 + 0.9 * (1 + math.cos(math.pi * share)) / 2)


def optimiser(model: nn.Module, settings: Settings) -> torch.optim.AdamW:
    matrices = [weight for weight in model.parameters() if weight.dim() >= 2]
    others = [weight for weight in model.parameters() if weight.dim() < 2]
    return torch.optim.AdamW(
        [
            {"params": matrices, "weight_decay": settings.decay},
            {"params": others, "weight_decay": 0.0},
        ],
        lr=settings.rate,
        betas=(0.9, 0.95),
    )


def fit(
    model: Transformer,
    draw: Draw,
    settings: Settings,
    measure: Callable[[Transformer], float] | None = None,
    report: Callable[[int, float, float], None] | None = None,
) -> Run:
    """Train the model in place. With a measure, the weights kept are those of the lowest one."""
    torch.set_num_threads(settings.threads)
    generator = torch.Generator().manual_seed(settings.seed)
    steps = optimiser(model, settings)
    run, lowest, kept = Run(), math.inf, None
    recent: list[float] = []
    started = time.perf_counter()
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(settings.seed)  # for the dropout
        for step in range(settings.steps):
            model.train()
            for group in steps.param_groups:
                group["lr"] = rate_at(step, settings)
            ids, targets = draw(generator)
            loss = next_token_loss(model(ids), targets)
            steps.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), settings.clip)
            steps.step()
            recent.append(loss.item())
            if (step + 1) % settings.every and step + 1 < settings.steps:
                continue
            held_out = measure(model) if measure else math.nan
            run.curve.append((step + 1, sum(recent) / len(recent), held_out))
            recent.clear()
            if held_out < lowest:
                lowest, run.best = held_out, step + 1
                kept = {k: v.clone() for k, v in model.state_dict().items()}
            if report:
                report(*run.curve[-1])
    if kept is not None:
        model.load_state_dict(kept)
    else:
        run.best = settings.steps
    run.seconds = time.perf_counter() - started
    model.eval()
    return run


def windows(stream: Tensor, context: int, batch: int) -> Draw:
    """Batches of random windows of a text. The targets are the same window, one token later."""
    if len(stream) <= context:
        raise ValueError(
            f"the text has {len(stream)} tokens, and a window needs {context + 1}"
        )

    def draw(generator: torch.Generator) -> Batch:
        starts = torch.randint(len(stream) - context, (batch,), generator=generator)
        rows = stream[starts.unsqueeze(1) + torch.arange(context + 1)]
        return rows[:, :-1], rows[:, 1:]

    return draw
