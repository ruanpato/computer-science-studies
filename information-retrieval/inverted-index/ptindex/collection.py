"""The collection: a CSV file with a document per row, of which the index reads three columns.

KEY identifies the document, ENUNCIADO is its statement in one or two sentences and EXCERTO the passage of
the decision it was taken from. The texts carry HTML tags and entities, which are removed. The file of
JurisTCU has 21 columns; the invented gazette of samples/ has only these three.
"""

import csv
import html
import re
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

BLOCK = re.compile(
    r"</?(?:p|br|div|li|ol|ul|table|tbody|thead|tr|td|th|h[1-6])\b[^<>]*>",
    re.IGNORECASE,
)
TAG = re.compile(r"</?[A-Za-z][^<>]*>")
SPACES = re.compile(r"\s+")
COLUMNS = {"key": "KEY", "statement": "ENUNCIADO", "excerpt": "EXCERTO"}
FIELDS = {
    "statement": ("statement",),
    "excerpt": ("excerpt",),
    "both": ("statement", "excerpt"),
}


class CollectionError(Exception):
    """A file that is not a collection this work can read."""


class Document(NamedTuple):
    key: str
    statement: str
    excerpt: str

    def texts(self, field: str) -> list[str]:
        return [getattr(self, name) for name in FIELDS[field]]


def plain_text(text: str) -> str:
    """The text without HTML: a tag that ends a block becomes a space, the others leave nothing."""
    if "<" in text:
        text = TAG.sub("", BLOCK.sub(" ", text))
    return SPACES.sub(" ", html.unescape(text)).strip()


def read_rows(path: Path) -> Iterator[dict[str, str]]:
    csv.field_size_limit(1 << 30)
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = [c for c in COLUMNS.values() if c not in (reader.fieldnames or ())]
        if missing:
            raise CollectionError(f"{path} has no column {', '.join(missing)}")
        yield from reader


def read_documents(path: Path) -> Iterator[Document]:
    seen = set()
    for row in read_rows(path):
        document = Document(
            row["KEY"], plain_text(row["ENUNCIADO"]), plain_text(row["EXCERTO"])
        )
        if not document.key or document.key in seen:
            raise CollectionError(
                f'{path}: the key "{document.key}" is empty or repeated'
            )
        seen.add(document.key)
        yield document
