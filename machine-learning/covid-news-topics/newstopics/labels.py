"""The labels of the topics, written by hand in labels.toml.

The program never makes a label. Each one is tied to the ten words it was written for, so a topic of another
model gets a label only when it has the same ten words, in any order.
"""

import tomllib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from newstopics.paths import LABELS


@dataclass(frozen=True)
class Label:
    label: str
    words: tuple[str, ...]
    why: str


def read_labels(path: Path = LABELS) -> list[Label]:
    if not path.is_file():
        return []
    with open(path, "rb") as handle:
        entries = tomllib.load(handle).get("topic", [])
    return [Label(e["label"], tuple(e["words"]), e["why"]) for e in entries]


def labels_for(
    tops: Sequence[Sequence[str]], labels: Sequence[Label]
) -> list[Label | None]:
    """The label of each topic, or None for one whose words no label was written for."""
    by_words = {frozenset(label.words): label for label in labels}
    return [by_words.get(frozenset(words)) for words in tops]
