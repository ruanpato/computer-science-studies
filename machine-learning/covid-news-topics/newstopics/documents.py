"""The processed collection, read from the format newsprep/1 of covid-news-preprocessing.

Only lemmas, ids and dates are kept. The topics read the title and the text of each article: the description
repeats the first sentence of the text in many articles, so joining it would count the lead twice.
"""

import hashlib
import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from newstopics.paths import CollectionMissing, processed_available

FORMAT = "newsprep/1"
FIELDS = ("title", "text")


@dataclass(frozen=True)
class Document:
    """An article as lists of lemmas, one list per field, so that no pair or window crosses two fields."""

    key: int
    date: str
    parts: tuple[tuple[str, ...], ...]


@dataclass(frozen=True)
class Collection:
    name: str
    digest: str
    documents: list[Document]

    @property
    def tokens(self) -> int:
        return sum(len(part) for d in self.documents for part in d.parts)


def digest_of(documents: Iterable[Document]) -> str:
    """The SHA-256 of what the topics read: the ids, the dates and the lemmas, in order."""
    digest = hashlib.sha256()
    for d in documents:
        line = json.dumps([d.key, d.date, d.parts], ensure_ascii=False)
        digest.update(line.encode("utf-8") + b"\n")
    return digest.hexdigest()


def read_collection(folder: Path) -> Collection:
    if not processed_available(folder):
        raise CollectionMissing(folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("format") != FORMAT:
        raise ValueError(
            f"{folder / 'manifest.json'}: format {manifest.get('format')!r}, not {FORMAT!r}; "
            "process the collection again"
        )
    documents = []
    with open(folder / "documents.jsonl", encoding="utf-8") as handle:
        for line in handle:
            record = json.loads(line)
            parts = tuple(tuple(record[name]) for name in FIELDS)
            documents.append(Document(record["id"], record["date"], parts))
    if len(documents) != manifest["documents"]:
        raise ValueError(
            f"{folder}: {len(documents)} documents, but the manifest says "
            f"{manifest['documents']}; process the collection again"
        )
    return Collection(manifest["source"]["dataset"], digest_of(documents), documents)
