"""The stopword list: the words that are not indexed.

The file has the format of the Snowball project: one word at the start of a line, and everything after a
vertical bar is a comment. The Snowball list for Portuguese has prepositions, articles, pronouns and the
forms of estar, haver, ser and ter, but not "é", which is added here.
"""

from pathlib import Path

ADDED = frozenset({"é"})


def parse_stopwords(text: str) -> frozenset[str]:
    words = {line.split("|", 1)[0].strip().lower() for line in text.splitlines()}
    return frozenset(words - {""}) | ADDED


def read_stopwords(path: Path) -> frozenset[str]:
    return parse_stopwords(path.read_text(encoding="utf-8"))
