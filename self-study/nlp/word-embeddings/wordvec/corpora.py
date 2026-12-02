"""The texts that the vectors are learned from, as sentences of words in lower case.

- "wikipedia": articles of the Portuguese Wikipedia, fetched by tools/fetch_dataset.py. The clean text is kept in build/,
  because cleaning takes longer than reading;
- "bosque": the Bosque treebank, which other works of this area use;
- "village": the invented text of wordvec.village, which needs no file.

The sentences are split and tokenised by the n-gram models. Punctuation and numbers are left aside.
"""

import hashlib
import os
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

from wordvec import (
    siblings,  # noqa: F401  (puts ngram on the path)
    village,
)
from wordvec.siblings import ROOT
from wordvec.wikitext import articles, paragraphs

from ngram.text import conllu_sentences, split_sentences, tokenize  # isort: skip

WORK = Path(__file__).resolve().parent.parent
BUILD = WORK / "build"


@dataclass(frozen=True)
class Dataset:
    name: str
    file: str
    sha256: str

    @property
    def path(self) -> Path:
        return ROOT / "data" / self.name / self.file

    @property
    def fetch(self) -> str:
        return f"uv run tools/fetch_dataset.py {self.name}"


WIKIPEDIA = Dataset(
    "ptwiki-articles-1",
    "ptwiki-20220420-pages-articles1.xml-p1p105695.bz2",
    "326bd879b70e73e6408eb98ddae0f8606d6e5b32d56de677626bce76e908dbec",
)
BOSQUE = Dataset(
    "ud-portuguese-bosque",
    "pt_bosque-ud-train.conllu",
    "b56d7124af821e2968302c38298904ec67af342304a33ae8a9dc4fa57df89648",
)
DATASETS = {"wikipedia": WIKIPEDIA, "bosque": BOSQUE}
CORPORA = ("wikipedia", "bosque", "village")


class DatasetMissing(Exception):
    def __init__(self, dataset: Dataset) -> None:
        super().__init__(
            f"The text is not here: {dataset.path} does not exist."
            f"\n  Fetch it from the root of the repository with: {dataset.fetch}"
            "\n  Or use the invented text of the work with: --corpus village"
        )


class DatasetChanged(Exception):
    pass


def checked(dataset: Dataset) -> Path:
    """The path of a fetched file whose SHA-256 is the registered one."""
    if not dataset.path.is_file():
        raise DatasetMissing(dataset)
    with open(dataset.path, "rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    if digest != dataset.sha256:
        raise DatasetChanged(
            f"{dataset.path} has the SHA-256 {digest}, not {dataset.sha256}."
        )
    return dataset.path


def words_of(sentence: str) -> list[str]:
    """The words of a sentence in lower case, without punctuation and numbers: 'O pato, 3 kg!' -> o pato kg"""
    return [token for token in tokenize(sentence) if token[0].isalpha()]


def wikipedia_sentences(path: Path) -> Iterator[list[str]]:
    """The sentences of two words or more of the articles of a dump, in the order of the dump. A sentence that came before
    is skipped: thousands of articles about towns were written from the same model, and differ only in the numbers."""
    seen: set[bytes] = set()
    for _, markup in articles(path):
        for paragraph in paragraphs(markup):
            for sentence in split_sentences(paragraph):
                words = words_of(sentence)
                mark = hashlib.blake2b(" ".join(words).encode(), digest_size=8).digest()
                if len(words) > 1 and mark not in seen:
                    seen.add(mark)
                    yield words


def first_words(sentences: Iterable[list[str]], limit: int) -> Iterator[list[str]]:
    """Whole sentences until `limit` words have passed."""
    words = 0
    for sentence in sentences:
        yield sentence
        words += len(sentence)
        if words >= limit:
            return


def clean_wikipedia(limit: int, say: Callable[[str], None]) -> Path:
    """The file of build/ with the first `limit` words of the clean Wikipedia, one sentence per line. It is written once,
    under another name until it is complete."""
    path = BUILD / f"wikipedia-{limit}.txt"
    if path.is_file():
        return path
    source = checked(WIKIPEDIA)
    say(f"Cleaning the articles of {source.name}; this happens once.")
    BUILD.mkdir(exist_ok=True)
    partial = path.with_name(f".{path.name}.{os.getpid()}")
    try:
        with open(partial, "w", encoding="utf-8", newline="\n") as file:
            file.writelines(
                " ".join(sentence) + "\n"
                for sentence in first_words(wikipedia_sentences(source), limit)
            )
        partial.replace(path)
    finally:
        partial.unlink(missing_ok=True)
    return path


def read(
    corpus: str, limit: int, say: Callable[[str], None] = lambda _: None
) -> list[list[str]]:
    """The sentences of one of CORPORA. `limit` is the number of words to take from Wikipedia."""
    if corpus == "village":
        return village.text()
    if corpus == "bosque":
        with open(checked(BOSQUE), encoding="utf-8") as file:
            return [words_of(sentence) for sentence in conllu_sentences(file)]
    if corpus != "wikipedia":
        raise ValueError(f"the corpus must be one of {', '.join(CORPORA)}")
    # One copy of each word is kept in memory, and not one per occurrence.
    seen: dict[str, str] = {}
    with open(clean_wikipedia(limit, say), encoding="utf-8") as file:
        return [[seen.setdefault(w, w) for w in line.split()] for line in file]
