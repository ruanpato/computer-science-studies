"""Ranking: a score for each document that has some term of the query, and the documents in its order.

With N documents, df(t) of them with the term t, tf(t, d) occurrences in the document d and |d| its length in
indexed tokens:

TF-IDF and cosine. The weight of a term is (1 + ln tf) * ln(N / df), in the document and in the query. The
score is the cosine of the angle between both vectors: the sum of the products of the weights, divided by
the lengths of the vectors.

BM25. The score is the sum, over the words of the query, of

    ln(1 + (N - df + 0.5) / (df + 0.5)) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * |d| / average length))

k1 says how fast the repetitions of a term stop counting (with k1 = 0 they never count), and b how much a long
document is discounted (with b = 0, nothing).

Both models add up the contributions term by term, reading one posting list after the other, so a document
without any term of the query is never touched.
"""

import heapq
import math
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import NamedTuple, Protocol

from ptindex.index import Index, Postings


class Contribution(NamedTuple):
    """What one term of the query adds to the score of a document."""

    term: str
    df: int
    tf: int
    idf: float
    score: float


class Model(Protocol):
    name: str

    def scores(self, terms: Sequence[str]) -> dict[int, float]: ...

    def explain(self, terms: Sequence[str], doc: int) -> list[Contribution]: ...


@dataclass
class Statistics:
    """What the models read of an index. The posting lists are decoded once each."""

    index: Index
    lists: dict[str, Postings] = field(default_factory=dict)
    _norms: list[float] = field(default_factory=list)

    def postings(self, term: str) -> Postings:
        if term not in self.lists:
            self.lists[term] = self.index.postings(term)
        return self.lists[term]

    def __len__(self) -> int:
        return len(self.index)

    @property
    def average_length(self) -> float:
        return self.index.occurrences / len(self.index)

    def idf(self, term: str) -> float:
        """ln(N / df), the inverse document frequency of TF-IDF; 0 for a term of every document."""
        df = self.index.df(term)
        return math.log(len(self.index) / df) if df else 0.0

    @property
    def norms(self) -> list[float]:
        """The length of the TF-IDF vector of each document. It takes one pass over the whole index."""
        if not self._norms:
            squares = [0.0] * len(self.index)
            for term in self.index.terms:
                idf = self.idf(term)
                postings = self.index.postings(term)
                for doc, tf in zip(postings.docs, postings.tfs, strict=True):
                    squares[doc] += ((1 + math.log(tf)) * idf) ** 2
            self._norms = [math.sqrt(square) for square in squares]
        return self._norms


@dataclass
class TfIdf:
    statistics: Statistics
    name: str = "tf-idf"

    def query_weights(self, terms: Iterable[str]) -> dict[str, float]:
        """The weights of the query, divided by the length of its vector."""
        counts = Counter(terms)
        weights = {
            term: (1 + math.log(tf)) * self.statistics.idf(term)
            for term, tf in counts.items()
        }
        norm = math.sqrt(sum(weight * weight for weight in weights.values()))
        return {term: weight / norm for term, weight in weights.items() if weight > 0}

    def scores(self, terms: Sequence[str]) -> dict[int, float]:
        norms = self.statistics.norms
        scores: dict[int, float] = {}
        for term, weight in self.query_weights(terms).items():
            factor = weight * self.statistics.idf(term)
            postings = self.statistics.postings(term)
            for doc, tf in zip(postings.docs, postings.tfs, strict=True):
                scores[doc] = scores.get(doc, 0.0) + factor * (1 + math.log(tf))
        return {doc: score / norms[doc] for doc, score in scores.items()}

    def explain(self, terms: Sequence[str], doc: int) -> list[Contribution]:
        found = []
        for term, weight in self.query_weights(terms).items():
            idf = self.statistics.idf(term)
            tf = frequency(self.statistics.postings(term), doc)
            part = (1 + math.log(tf)) * idf if tf else 0.0
            found.append(
                Contribution(
                    term, self.statistics.index.df(term), tf, idf,
                    weight * part / self.statistics.norms[doc] if tf else 0.0,
                )
            )  # fmt: skip
        return found


@dataclass
class Bm25:
    statistics: Statistics
    k1: float = 1.2
    b: float = 0.75
    name: str = "bm25"

    def __post_init__(self) -> None:
        if self.k1 < 0 or not 0 <= self.b <= 1:
            raise ValueError("k1 has to be 0 or more, and b between 0 and 1")
        average = self.statistics.average_length
        self.discounts = [
            self.k1 * (1 - self.b + self.b * length / average)
            for length in self.statistics.index.lengths
        ]

    def idf(self, term: str) -> float:
        df = self.statistics.index.df(term)
        return math.log(1 + (len(self.statistics) - df + 0.5) / (df + 0.5))

    def scores(self, terms: Sequence[str]) -> dict[int, float]:
        scores: dict[int, float] = {}
        discounts = self.discounts
        for term, count in Counter(terms).items():
            postings = self.statistics.postings(term)
            factor = count * self.idf(term) * (self.k1 + 1)
            for doc, tf in zip(postings.docs, postings.tfs, strict=True):
                scores[doc] = scores.get(doc, 0.0) + factor * tf / (tf + discounts[doc])
        return scores

    def explain(self, terms: Sequence[str], doc: int) -> list[Contribution]:
        found = []
        for term, count in Counter(terms).items():
            idf = self.idf(term)
            tf = frequency(self.statistics.postings(term), doc)
            part = tf * (self.k1 + 1) / (tf + self.discounts[doc]) if tf else 0.0
            found.append(
                Contribution(
                    term, self.statistics.index.df(term), tf, idf, count * idf * part
                )
            )
        return found


def frequency(postings: Postings, doc: int) -> int:
    """The occurrences of a term in a document, 0 when it is not there."""
    for found, tf in zip(postings.docs, postings.tfs, strict=True):
        if found == doc:
            return tf
    return 0


def rank(scores: Mapping[int, float], limit: int = 1000) -> list[tuple[int, float]]:
    """The documents with the highest scores, the best first. Equal scores follow the order of the
    collection, so the same query always gives the same list."""
    return heapq.nsmallest(limit, scores.items(), key=lambda item: (-item[1], item[0]))


def query_terms(index: Index, text: str) -> list[str]:
    """The terms of a query, with the accents restored and repeated words kept."""
    return [term for _, term in index.analyzer.query(text, index.accents).terms]
