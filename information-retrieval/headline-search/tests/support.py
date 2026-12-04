"""What the tests share: the paths, small collections written in a test, and a command with its output."""

import io
import sys
import unittest
from importlib.util import find_spec
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WORK))
for name in ("inverted-index", "retrieval-models"):
    sys.path.insert(0, str(WORK.parent / name))

from ptindex.analysis import Analyzer

from headline_search import cli
from headline_search.collection import Headline
from headline_search.engine import Engine

needs_scraper = unittest.skipUnless(
    find_spec("requests") and find_spec("bs4"),
    "the scraper needs requests and beautifulsoup4",
)


def engine_of(*texts: str, stopwords: frozenset[str] = frozenset()) -> Engine:
    """An engine on headlines without a stemmer, with the keys 1, 2, 3 and so on."""
    headlines = [
        Headline(str(number), text, "2026-03-01", "A SITE", 1)
        for number, text in enumerate(texts, 1)
    ]
    return Engine.of(headlines, Analyzer(stopwords))


def keys(engine: Engine, text: str, limit: int = 10, typing: bool = False) -> list[str]:
    results = engine.search(text, limit, typing).results
    return [engine.headlines[result.doc].key for result in results]


def run(*argv: str) -> str:
    """What a command prints; it fails when the command does."""
    out = io.StringIO()
    status = cli.main(["--no-color", *argv], out)
    if status:
        raise AssertionError(f"{argv} ended with status {status}: {out.getvalue()}")
    return out.getvalue()
