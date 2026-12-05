"""The collections: passages with a key and a text."""

import csv
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import ptindex.cli
from ptindex.analysis import Analyzer
from ptindex.collection import Document, read_documents
from ptindex.index import Index
from ptindex.paths import COLLECTION, SAMPLE_COLLECTION, checked

from dense.paths import SAMPLES


@dataclass(frozen=True)
class Passage:
    key: str
    text: str


@dataclass(frozen=True)
class Collection:
    name: str
    passages: list[Passage]
    index: Index  # of the terms, for BM25

    def __len__(self) -> int:
        return len(self.passages)

    def number(self, key: str) -> int:
        return self.index.keys.index(key)


def collection_of(name: str, passages: list[Passage], analyzer: Analyzer) -> Collection:
    documents = [Document(passage.key, passage.text, "") for passage in passages]
    return Collection(
        name, passages, ptindex.cli.build_index(analyzer, documents, "statement")
    )


def read_passages(path: Path) -> list[Passage]:
    """A CSV file with the columns KEY and TEXT."""
    with open(path, encoding="utf-8", newline="") as file:
        return [Passage(row["KEY"], row["TEXT"]) for row in csv.DictReader(file)]


def juristcu() -> Collection:
    """The 16,045 statements of JurisTCU: the summary of one or two sentences that each decision has."""
    passages = [
        Passage(document.key, document.statement)
        for document in read_documents(checked(COLLECTION))
    ]
    return collection_of("juristcu", passages, ptindex.cli.analyzer_of(False))


def gazette() -> Collection:
    """The invented gazette of Brejo, with the statement and the excerpt of each act together."""
    passages = [
        Passage(document.key, f"{document.statement} {document.excerpt}")
        for document in read_documents(SAMPLE_COLLECTION)
    ]
    return collection_of("gazette", passages, ptindex.cli.analyzer_of(True))


def village() -> Collection:
    """The notice board of Vila Marreca, the village that the word vectors of the demo and of the tests know."""
    passages = read_passages(SAMPLES / "notice-board.csv")
    return collection_of("village", passages, ptindex.cli.analyzer_of(True))


COLLECTIONS: dict[str, Callable[[], Collection]] = {
    "juristcu": juristcu,
    "gazette": gazette,
    "village": village,
}
