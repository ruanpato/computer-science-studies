"""Where the texts come from: the files of the Bosque treebank, the sample text of the work, or any text file."""

from pathlib import Path
from typing import NamedTuple

WORK = Path(__file__).resolve().parents[1]
ROOT = WORK.parents[2]
SAMPLE = {
    part: WORK / "samples" / f"vila-marreca-{part}.txt" for part in ("train", "test")
}
DATASETS = {"train": "ud-portuguese-bosque", "test": "ud-portuguese-bosque-test"}
TREEBANK = {
    part: ROOT / "data" / name / f"pt_bosque-ud-{part}.conllu"
    for part, name in DATASETS.items()
}
FETCH = f"uv run tools/fetch_dataset.py {' '.join(DATASETS.values())}"


class CorpusMissing(Exception):
    """A file of the treebank has not been fetched."""


class Parts(NamedTuple):
    name: str
    train: list[str]  # the texts the merges are learned from
    test: list[str]  # the texts that only measure


def read_texts(path: Path) -> list[str]:
    """The texts of a file: one per sentence of a .conllu file, or the whole of any other file, unchanged."""
    text = path.read_bytes().decode("utf-8")
    if path.suffix != ".conllu":
        return [text]
    mark = "# text = "
    return [line[len(mark) :] for line in text.split("\n") if line.startswith(mark)]


def available() -> bool:
    return all(path.is_file() for path in TREEBANK.values())


def load_sample() -> Parts:
    texts = (read_texts(SAMPLE[part])[0].splitlines() for part in ("train", "test"))
    return Parts("the sample text of Vila Marreca", *texts)


def load_treebank() -> Parts:
    for path in TREEBANK.values():
        if not path.is_file():
            raise CorpusMissing(path.relative_to(ROOT).as_posix())
    texts = (read_texts(TREEBANK[part]) for part in ("train", "test"))
    return Parts("the Bosque treebank", *texts)
