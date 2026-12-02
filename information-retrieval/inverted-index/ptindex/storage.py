"""The index on disk: a folder with eight files, described in the README.

manifest.json is written last and names every other file with its size and SHA-256, so that a folder that
was not written to the end, or that changed afterwards, is refused. The folder has copies of the stemmer
rules and of the stopword list that made the index, and needs nothing else to answer queries.
"""

import json
from pathlib import Path

from ptindex.analysis import read_analyzer
from ptindex.codes import CODECS
from ptindex.index import Index, TermInfo
from ptindex.paths import sha256_of

FORMAT = "ptindex"
VERSION = 1
DOCUMENTS, TERMS, ACCENTS = "documents.tsv", "terms.tsv", "accents.tsv"
POSTINGS, POSITIONS = "postings.bin", "positions.bin"
RULES, STOPWORDS = "rules.rslp", "stopwords.txt"
MANIFEST = "manifest.json"


class StorageError(Exception):
    """A folder that does not hold an index this program can read."""


def _write_table(path: Path, rows) -> None:
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.writelines("\t".join(map(str, row)) + "\n" for row in rows)


def _read_table(path: Path) -> list[list[str]]:
    with open(path, encoding="utf-8", newline="\n") as handle:
        return [line.rstrip("\n").split("\t") for line in handle]


def save(
    index: Index,
    folder: Path,
    rules: Path | None,
    stopwords: Path | None,
    collection: dict[str, str],
) -> dict:
    """Write the index into a folder and return its manifest. rules and stopwords are the files the
    analyser was read from, or None when it was made without them."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / MANIFEST).unlink(missing_ok=True)
    _write_table(folder / DOCUMENTS, zip(index.keys, index.lengths, strict=True))
    _write_table(folder / TERMS, ((term, *info) for term, info in index.terms.items()))
    _write_table(folder / ACCENTS, index.accents.items())
    (folder / POSTINGS).write_bytes(index.postings_data)
    (folder / POSITIONS).write_bytes(index.positions_data)
    names = [DOCUMENTS, TERMS, ACCENTS, POSTINGS, POSITIONS]
    for name, source in ((RULES, rules), (STOPWORDS, stopwords)):
        if source is None:
            (folder / name).unlink(missing_ok=True)
        else:
            (folder / name).write_bytes(source.read_bytes())
            names.append(name)
    manifest = {
        "format": FORMAT,
        "version": VERSION,
        "codec": index.codec_name,
        "field": index.field,
        "collection": collection,
        "counts": {
            "documents": len(index),
            "terms": len(index.terms),
            "postings": sum(info.df for info in index.terms.values()),
            "positions": index.occurrences,
        },
        "files": {
            name: {
                "bytes": (folder / name).stat().st_size,
                "sha256": sha256_of(folder / name),
            }
            for name in names
        },
    }
    text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    (folder / MANIFEST).write_text(text, encoding="utf-8", newline="\n")
    return manifest


def read_manifest(folder: Path) -> dict:
    path = folder / MANIFEST
    if not path.is_file():
        raise StorageError(
            f"there is no index in {folder}; make one with: python -m ptindex build"
        )
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise StorageError(f"{path} is not JSON: {error}") from error
    if not isinstance(manifest, dict) or manifest.get("format") != FORMAT:
        raise StorageError(f"{path} does not describe an index of this program")
    if manifest.get("version") != VERSION or manifest.get("codec") not in CODECS:
        raise StorageError(
            f"{path} has version {manifest.get('version')} and code {manifest.get('codec')}; this program "
            f"reads version {VERSION} with {', '.join(CODECS)}; build the index again"
        )
    return manifest


def load(folder: Path) -> Index:
    """The index of a folder, after its files are checked against the manifest."""
    manifest = read_manifest(folder)
    for name, entry in manifest["files"].items():
        path = folder / name
        if not path.is_file() or sha256_of(path) != entry["sha256"]:
            raise StorageError(
                f"{path} is missing or is not the file of the manifest; build the index again"
            )
    documents = _read_table(folder / DOCUMENTS)
    files = manifest["files"]
    return Index(
        read_analyzer(
            folder / RULES if RULES in files else None,
            folder / STOPWORDS if STOPWORDS in files else None,
        ),
        manifest["codec"],
        manifest["field"],
        [key for key, _ in documents],
        [int(length) for _, length in documents],
        {row[0]: TermInfo(*map(int, row[1:])) for row in _read_table(folder / TERMS)},
        (folder / POSTINGS).read_bytes(),
        (folder / POSITIONS).read_bytes(),
        {folded: word for folded, word in _read_table(folder / ACCENTS)},
    )
