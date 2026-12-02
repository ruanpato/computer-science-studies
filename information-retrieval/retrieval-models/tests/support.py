"""What the tests share: the paths, and the tiny collection of the note."""

import sys
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORK))
sys.path.insert(0, str(WORK.parent / "inverted-index"))

from ptindex.analysis import Analyzer
from ptindex.index import Index, IndexBuilder

# The collection of the worked examples: four documents of four words, no stopwords and no stemmer.
TINY = {
    "A": "pastel pastel feira",
    "B": "pastel lago",
    "C": "lago capivara capivara capivara",
    "D": "feira chuva chuva",
}


def index_of(texts: dict[str, str], stopwords: frozenset[str] = frozenset()) -> Index:
    builder = IndexBuilder(Analyzer(stopwords))
    for key, text in texts.items():
        builder.add(key, [text])
    return builder.finish()


def by_key(index: Index, scores: dict[int, float]) -> dict[str, float]:
    return {index.keys[doc]: score for doc, score in scores.items()}
