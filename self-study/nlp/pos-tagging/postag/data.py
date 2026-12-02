"""Where the sentences come from: the three files of the Bosque treebank, or the sample text of the work."""

from pathlib import Path
from typing import NamedTuple

from postag.corpus import Corpus, read_corpus

WORK = Path(__file__).resolve().parents[1]
ROOT = WORK.parents[2]
SAMPLE = {
    part: WORK / "samples" / f"vila-marreca-{part}.txt" for part in ("train", "test")
}
DATASETS = {
    "train": "ud-portuguese-bosque",
    "dev": "ud-portuguese-bosque-dev",
    "test": "ud-portuguese-bosque-test",
}
FILES = {
    part: ROOT / "data" / name / f"pt_bosque-ud-{part}.conllu"
    for part, name in DATASETS.items()
}
FETCH = f"uv run tools/fetch_dataset.py {' '.join(DATASETS.values())}"


class CorpusMissing(Exception):
    """A file of the treebank has not been fetched."""


class Parts(NamedTuple):
    name: str
    train: Corpus
    dev: Corpus  # to choose the settings
    test: Corpus  # to measure once


def available() -> bool:
    return all(path.is_file() for path in FILES.values())


def load_sample() -> Parts:
    test = read_corpus(SAMPLE["test"])
    return Parts("the sample text", read_corpus(SAMPLE["train"]), test, test)


def load_treebank() -> Parts:
    for path in FILES.values():
        if not path.is_file():
            raise CorpusMissing(str(path.relative_to(ROOT).as_posix()))
    return Parts("the Bosque treebank", *(read_corpus(p) for p in FILES.values()))
