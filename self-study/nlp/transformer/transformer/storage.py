"""A model in one file: its size, its vocabulary, its weights and the record of its training."""

from dataclasses import asdict
from pathlib import Path

import torch

from transformer.model import Config, Transformer
from transformer.tokens import Tokens, loads
from transformer.training import Run


def save(path: Path, model: Transformer, tokens: Tokens, run: Run) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "config": asdict(model.config),
            "tokens": [tokens.kind, tokens.dumps()],
            "weights": model.state_dict(),
            "run": asdict(run),
        },
        path,
    )


def load(path: Path) -> tuple[Transformer, Tokens, Run]:
    """Reads numbers and text only (weights_only): a file of another origin cannot run code."""
    saved = torch.load(path, weights_only=True)
    model = Transformer(Config(**saved["config"]))
    model.load_state_dict(saved["weights"])
    model.eval()
    return model, loads(*saved["tokens"]), Run(**saved["run"])
