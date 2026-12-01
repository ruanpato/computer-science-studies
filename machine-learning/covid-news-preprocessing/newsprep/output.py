"""The processed collection on disk, the input of the topic extraction.

A folder with three files, all UTF-8 with Unix line ends; the same input gives the same bytes:

- documents.jsonl: one JSON object per article kept, in the order of the CSV file, with the keys
  id (the row number the CSV gives the article), row (its position among the data rows, from 0),
  date ("2020-05-03T01:30"), url, and title, description and text, each a list of lemmas;
- vocabulary.tsv: a header and one line per lemma: the lemma, the number of documents that hold it and its
  number of occurrences, the most frequent first, ties in alphabetical order;
- manifest.json: the format name, the SHA-256 of the input and of the lexicon, the steps, the counts of
  articles kept and dropped, and the tokens and types after each step.
"""

import json
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from newsprep.collection import FIELDS, Article, select
from newsprep.pipeline import STEPS, Pipeline, Vocabulary
from newsprep.stopwords import STOPWORDS

FORMAT = "newsprep/1"
DOCUMENTS = "documents.jsonl"
VOCABULARY = "vocabulary.tsv"
MANIFEST = "manifest.json"


@dataclass(frozen=True)
class Source:
    dataset: str
    file: str
    sha256: str
    lexicon: str
    lexicon_sha256: str


@dataclass(frozen=True)
class Report:
    out: Path
    rows: int
    kept: int
    malformed: list[int]
    duplicates: int
    vocabulary: Vocabulary


def document(article: Article, pipeline: Pipeline, vocabulary: Vocabulary) -> dict:
    record: dict = {
        "id": int(article.key),
        "row": article.row,
        "date": article.date,
        "url": article.url,
    }
    for name in FIELDS:
        trace = pipeline.trace(article.field(name))
        vocabulary.add(trace)
        record[name] = trace.lemmas
    return record


def process_collection(
    articles: list[Article],
    pipeline: Pipeline,
    out: Path,
    source: Source,
    keep_duplicates: bool = False,
) -> Report:
    """Process the articles the selection keeps and write the three files into out."""
    chosen = select(articles, keep_duplicates)
    vocabulary = Vocabulary()
    occurrences: Counter = Counter()
    documents: Counter = Counter()
    out.mkdir(parents=True, exist_ok=True)
    with open(out / DOCUMENTS, "w", encoding="utf-8", newline="\n") as handle:
        for article in chosen.kept:
            record = document(article, pipeline, vocabulary)
            lemmas = [lemma for name in FIELDS for lemma in record[name]]
            occurrences.update(lemmas)
            documents.update(set(lemmas))
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    with open(out / VOCABULARY, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("lemma\tdocuments\toccurrences\n")
        handle.writelines(
            f"{lemma}\t{documents[lemma]}\t{count}\n"
            for lemma, count in sorted(
                occurrences.items(), key=lambda item: (-item[1], item[0])
            )
        )
    report = Report(
        out,
        len(articles),
        len(chosen.kept),
        [a.row for a in chosen.malformed],
        len(chosen.duplicates),
        vocabulary,
    )
    manifest = {
        "format": FORMAT,
        "source": {
            "dataset": source.dataset,
            "file": source.file,
            "sha256": source.sha256,
            "rows": report.rows,
        },
        "lexicon": {"name": source.lexicon, "sha256": source.lexicon_sha256},
        "stopwords": {
            "source": "scikit-learn ENGLISH_STOP_WORDS and the clitics n't 's 're 've 'll 'd 'm",
            "count": len(pipeline.stopwords),
            "same_as_default": pipeline.stopwords == STOPWORDS,
        },
        "fields": list(FIELDS),
        "steps": list(STEPS),
        "documents": report.kept,
        "dropped": {
            "malformed_rows": report.malformed,
            "duplicates": report.duplicates,
        },
        "vocabulary": [
            {"step": step, "tokens": tokens, "types": types}
            for step, tokens, types in vocabulary.rows()
        ],
    }
    with open(out / MANIFEST, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return report


def read_documents(folder: Path) -> Iterator[dict]:
    with open(folder / DOCUMENTS, encoding="utf-8") as handle:
        for line in handle:
            yield json.loads(line)


def read_manifest(folder: Path) -> dict:
    manifest = json.loads((folder / MANIFEST).read_text(encoding="utf-8"))
    if manifest.get("format") != FORMAT:
        raise ValueError(
            f"{folder / MANIFEST}: format {manifest.get('format')!r}, not {FORMAT!r}"
        )
    return manifest


def read_vocabulary(folder: Path) -> list[tuple[str, int, int]]:
    lines = (folder / VOCABULARY).read_text(encoding="utf-8").splitlines()[1:]
    rows = []
    for line in lines:
        lemma, docs, count = line.split("\t")
        rows.append((lemma, int(docs), int(count)))
    return rows
