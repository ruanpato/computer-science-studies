"""Where the frequencies come from: the Bosque corpus, or the invented text of the work when it was not fetched."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

from breaker import CIPHER_WORK, ROOT, WORK

CORPUS = ROOT / "data" / "ud-portuguese-bosque" / "pt_bosque-ud-train.conllu"
FETCH = "uv run tools/fetch_dataset.py ud-portuguese-bosque"
POCKET = WORK / "samples" / "pocket-corpus.txt"
REPORT = CIPHER_WORK / "samples" / "pamonha-affair.txt"

BLOCK = 50  # sentences kept together, so that a held-out passage is made of neighbours
PARTS = 10  # one block in ten is held out


@dataclass(frozen=True, slots=True)
class Source:
    """A text to count the frequencies in, and another one, never counted, to attack."""

    name: str
    training: str
    held_out: str


def conllu_sentences(lines: Iterable[str]) -> Iterator[str]:
    """The raw text of each sentence of a CoNLL-U file, from its '# text = ...' line."""
    for line in lines:
        if line.startswith("# text = "):
            yield line.removeprefix("# text = ").strip()


def split(sentences: list[str]) -> tuple[list[str], list[str]]:
    """The training and the held-out sentences: the last of every ten blocks is held out."""
    parts: tuple[list[str], list[str]] = ([], [])
    for i, sentence in enumerate(sentences):
        parts[i // BLOCK % PARTS == PARTS - 1].append(sentence)
    return parts


def bosque(path: Path | None = None) -> Source:
    with open(path or CORPUS, encoding="utf-8") as lines:
        training, held_out = split(list(conllu_sentences(lines)))
    return Source("the Bosque corpus", "\n".join(training), "\n".join(held_out))


def pocket() -> Source:
    """The invented text of this work, and the report of the cipher work as the one to attack."""
    return Source(
        "the pocket text",
        POCKET.read_text(encoding="utf-8"),
        REPORT.read_text(encoding="utf-8"),
    )
