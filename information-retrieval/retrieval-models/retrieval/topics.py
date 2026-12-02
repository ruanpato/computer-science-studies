"""The queries of a collection and the judgements of their documents, in the files of JurisTCU.

query.csv has the columns ID, TEXT and SOURCE; qrel.csv has QUERY_ID, DOC_ID, SCORE, ENGINE and RANK, of which
the first three are read. The score goes from 0 (irrelevant) to 3 (highly relevant).
"""

import csv
from pathlib import Path
from typing import NamedTuple


class TopicError(Exception):
    """A file of queries or judgements that cannot be read."""


class Topic(NamedTuple):
    """A query, where it came from, and the degree of relevance of each judged document."""

    id: str
    text: str
    source: str
    judgements: dict[str, int]


def _rows(path: Path, columns: tuple[str, ...]) -> list[dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = [c for c in columns if c not in (reader.fieldnames or ())]
        if missing:
            raise TopicError(f"{path} has no column {', '.join(missing)}")
        return list(reader)


def read_topics(queries: Path, judgements: Path) -> list[Topic]:
    topics = {
        row["ID"]: Topic(row["ID"], row["TEXT"], row["SOURCE"], {})
        for row in _rows(queries, ("ID", "TEXT", "SOURCE"))
    }
    for row in _rows(judgements, ("QUERY_ID", "DOC_ID", "SCORE")):
        if row["QUERY_ID"] not in topics or not row["SCORE"].isdigit():
            raise TopicError(f"{judgements}: the row {row} has no query or no score")
        topics[row["QUERY_ID"]].judgements[row["DOC_ID"]] = int(row["SCORE"])
    return list(topics.values())
