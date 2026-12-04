"""How good the answers are on queries whose relevant headlines were marked by hand, and why.

Every headline of samples/ was read for every query, so a headline without a mark is irrelevant, and not unknown.
"""

import random
from collections import Counter
from collections.abc import Sequence
from typing import NamedTuple

from ptindex.index import Index
from retrieval import metrics
from retrieval.experiment import Result, run, systems
from retrieval.models import Bm25, Statistics, query_terms
from retrieval.topics import Topic

PLACES = (1, 3, 5, 10)


class Precision(NamedTuple):
    """Of the first k places of a query: the part with a relevant headline, and the highest value that part can
    have. With fewer than k relevant headlines, some places are wrong whatever the order is."""

    k: int
    value: float
    ceiling: float

    @property
    def reached(self) -> float:
        """The relevant headlines found, divided by the most that fit in the k places."""
        return self.value / self.ceiling


def precision(ranking: Sequence[str], relevant: set[str], k: int) -> Precision:
    return Precision(
        k, metrics.precision_at(ranking, relevant, k), min(len(relevant), k) / k
    )


class Measured(NamedTuple):
    """One model on all the queries."""

    result: Result
    precisions: list[dict[int, Precision]]

    @property
    def name(self) -> str:
        return self.result.name

    def mean(self, k: int) -> Precision:
        chosen = [query[k] for query in self.precisions]
        return Precision(
            k,
            metrics.mean([p.value for p in chosen]),
            metrics.mean([p.ceiling for p in chosen]),
        )

    def reached(self, k: int) -> float:
        """The mean over the queries, so that each one counts the same."""
        return metrics.mean([query[k].reached for query in self.precisions])


def measure(index: Index, topics: Sequence[Topic]) -> list[Measured]:
    """The Boolean model with every word, TF-IDF and BM25 of retrieval."""
    measured = []
    for system in systems(index):
        result = run(system, topics)
        measured.append(
            Measured(
                result,
                [
                    {
                        k: precision(ranking, metrics.relevant_docs(t.judgements), k)
                        for k in PLACES
                    }
                    for t, ranking in zip(topics, result.rankings, strict=True)
                ],
            )
        )
    return measured


class Shape(NamedTuple):
    """How long the documents of an index are, and how often a term is repeated in one."""

    lengths: Counter[int]
    frequencies: Counter[int]

    @property
    def mean_length(self) -> float:
        return sum(n * count for n, count in self.lengths.items()) / sum(
            self.lengths.values()
        )

    @property
    def once(self) -> float:
        """The part of the postings with a term frequency of 1."""
        return self.frequencies[1] / sum(self.frequencies.values())


def shape(index: Index) -> Shape:
    frequencies: Counter[int] = Counter()
    for term in index.terms:
        frequencies.update(index.postings(term).tfs)
    return Shape(Counter(index.lengths), frequencies)


def weight(tf: int, length: float, average: float, k1: float, b: float) -> float:
    """What BM25 multiplies the idf of a term by."""
    return tf * (k1 + 1) / (tf + k1 * (1 - b + b * length / average))


class Ties(NamedTuple):
    """The nDCG@10 of BM25 with equal scores in each of three orders, and how much of the first ten is tied."""

    k1: float
    b: float
    tied: float
    collection: float
    reverse: float
    shuffled: float


def ties(
    index: Index,
    topics: Sequence[Topic],
    k1: float,
    b: float,
    rounds: int = 200,
    seed: int = 150,
) -> Ties:
    """Equal scores say nothing about which headline is better, and the order of the collection, which decides
    between them, is the order of the days. Here they are also put in the reverse order and, many times, in a
    random one. Scores that differ only in their last digits count as equal."""
    rng = random.Random(seed)
    model = Bm25(Statistics(index), k1, b)
    tied, orders = [], ([], [], [])
    for topic in topics:
        scores = model.scores(query_terms(index, topic.text))
        values = {doc: round(score, 9) for doc, score in scores.items()}

        def value(docs: Sequence[int], values=values, judged=topic.judgements) -> float:
            ranking = sorted(docs, key=lambda doc: -values[doc])  # stable
            return metrics.ndcg_at([index.keys[doc] for doc in ranking], judged, 10)

        docs = sorted(values)
        counts = Counter(values.values())
        top = sorted(values.values(), reverse=True)[:10]
        tied.append(sum(counts[score] > 1 for score in top) / len(top))
        orders[0].append(value(docs))
        orders[1].append(value(docs[::-1]))
        for _ in range(rounds):
            rng.shuffle(docs)
            orders[2].append(value(docs))
    return Ties(k1, b, metrics.mean(tied), *(metrics.mean(order) for order in orders))
