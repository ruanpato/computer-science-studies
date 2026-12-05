"""What several tests share: the folder of the work, the village with its vectors, and a tiny language model."""

import sys
import tempfile
import unittest
from functools import cache
from pathlib import Path

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK))

import torch

from dense import paths, store
from dense.experiment import Engine
from dense.qwen import Config, Qwen
from dense.tokens import Subwords

TINY = Config(
    vocabulary=263, context=2048, width=24, heads=6, shared=2, layers=2, inner=40
)


@cache
def village() -> Engine:
    return store.open_engine("village", ("words", "idf"), 1, lambda _: None)


def byte_tokens() -> Subwords:
    """A vocabulary of the 256 bytes and one word, with the special tokens of the language model."""
    special = ("<|endoftext|>", "<|im_start|>", "<|im_end|>")
    return Subwords(
        {bytes([i]): i for i in range(256)} | {b"pa": 256, b"to": 257, b"pato": 258},
        r"\s?\w+|\s+|[^\w\s]+",
        {name: 260 + i for i, name in enumerate(special)},
    )


def tiny_model(config: Config = TINY, seed: int = 0) -> Qwen:
    """A language model that was never trained: good enough to check how the parts work together."""
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed)
        return Qwen(config).eval().requires_grad_(False)


def needs(*datasets) -> object:
    """Skips a test when the files it reads were not fetched."""
    gone = store.missing(datasets)
    reason = f"{gone.name} has not been fetched (see README.md)" if gone else ""
    return unittest.skipIf(gone is not None, reason)


def temporary_folder(case: type[unittest.TestCase]) -> Path:
    folder = tempfile.TemporaryDirectory()
    case.addClassCleanup(folder.cleanup)
    return Path(folder.name)


__all__ = ["TINY", "WORK", "byte_tokens", "needs", "paths", "temporary_folder", "tiny_model", "village"]  # fmt: skip
