"""Headlines that tell the same news with other words.

Two headlines are compared by their terms: the Jaccard index is the number of terms that both have, divided by
the number of terms that at least one has. It is 1 for the same terms in any order and 0 for none in common.
"""

from collections import Counter
from collections.abc import Iterable, Sequence
from itertools import combinations
from typing import NamedTuple

from ptindex.index import Index

THRESHOLD = 0.5
Pair = tuple[int, int]


def term_sets(index: Index) -> list[frozenset[str]]:
    """The terms of each document, read from the posting lists."""
    sets: list[set[str]] = [set() for _ in range(len(index))]
    for term in index.terms:
        for doc in index.postings(term).docs:
            sets[doc].add(term)
    return [frozenset(terms) for terms in sets]


def jaccard(a: frozenset[str], b: frozenset[str]) -> float:
    common = len(a & b)
    return common / (len(a) + len(b) - common) if common else 0.0


def pairs(index: Index) -> dict[Pair, float]:
    """The Jaccard index of every pair of documents with a term in common. The posting list of each term names
    the pairs that share it, so the pairs with nothing in common are never looked at."""
    sizes = [0] * len(index)
    common: Counter[Pair] = Counter()
    for term in index.terms:
        docs = index.postings(term).docs
        for doc in docs:
            sizes[doc] += 1
        common.update(combinations(docs, 2))
    return {
        (a, b): count / (sizes[a] + sizes[b] - count)
        for (a, b), count in common.items()
    }


class Folded(NamedTuple):
    """A result, and the ones after it that tell the same news."""

    doc: int
    score: float
    similar: list[int]


def fold(
    ranking: Iterable[tuple[int, float]],
    sets: Sequence[frozenset[str]],
    limit: int,
    threshold: float = THRESHOLD,
) -> list[Folded]:
    """The first results of a ranking, each one with the later ones that are similar to it. A result joins the
    first one it is similar to and is compared with nothing else, so a chain of small changes does not put
    together two headlines that have little in common."""
    shown: list[Folded] = []
    for doc, score in ranking:
        for result in shown:
            if jaccard(sets[result.doc], sets[doc]) >= threshold:
                result.similar.append(doc)
                break
        else:
            if len(shown) < limit:
                shown.append(Folded(doc, score, []))
    return shown


class Found(NamedTuple):
    """How a threshold does against the pairs marked by hand."""

    threshold: float
    pairs: int
    right: int
    marked: int

    @property
    def precision(self) -> float:
        return self.right / self.pairs if self.pairs else 0.0

    @property
    def recall(self) -> float:
        return self.right / self.marked


def compare(
    found: dict[Pair, float], marked: set[Pair], thresholds: Iterable[float]
) -> list[Found]:
    rows = []
    for threshold in thresholds:
        taken = {pair for pair, value in found.items() if value >= threshold}
        rows.append(Found(threshold, len(taken), len(taken & marked), len(marked)))
    return rows
