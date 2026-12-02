"""The models on every query of a collection, and what the metrics say of each."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import NamedTuple

from ptindex.index import Index

from retrieval import boolean, metrics
from retrieval.models import Bm25, Model, Statistics, TfIdf, query_terms, rank
from retrieval.topics import Topic

K1_VALUES = (0.0, 0.3, 0.6, 0.9, 1.2, 1.6, 2.0, 3.0)
B_VALUES = (0.0, 0.25, 0.5, 0.75, 1.0)


class System(NamedTuple):
    """A name and the function from the text of a query to a ranking of document keys."""

    name: str
    search: Callable[[str], list[str]]


def ranked(index: Index, model: Model, depth: int = 1000) -> System:
    def search(text: str) -> list[str]:
        scores = model.scores(query_terms(index, text))
        return [index.keys[doc] for doc, _ in rank(scores, depth)]

    return System(model.name, search)


def boolean_all(index: Index) -> System:
    """The documents with every word of the query. The model gives a set, not an order, and the documents
    are read in the order of the collection."""

    def search(text: str) -> list[str]:
        words = [token.text for token, term, _ in index.analyzer.analyse(text) if term]
        node = boolean.And(tuple(boolean.Leaf(word) for word in words))
        return [index.keys[doc] for doc in boolean.evaluate(index, node) or []]

    return System("boolean and", search)


def systems(index: Index, k1: float = 1.2, b: float = 0.75) -> list[System]:
    statistics = Statistics(index)
    return [
        boolean_all(index),
        ranked(index, TfIdf(statistics)),
        ranked(index, Bm25(statistics, k1, b)),
    ]


class Measured(NamedTuple):
    """The metrics of one query."""

    p10: float
    r10: float
    mrr10: float
    ndcg10: float
    ap: float
    bpref: float
    judged10: float
    precision: float
    recall: float
    retrieved: float


def measure(ranking: Sequence[str], topic: Topic, threshold: int) -> Measured:
    judgements = topic.judgements
    relevant = metrics.relevant_docs(judgements, threshold)
    return Measured(
        metrics.precision_at(ranking, relevant, 10),
        metrics.recall(ranking[:10], relevant),
        metrics.reciprocal_rank(ranking[:10], relevant),
        metrics.ndcg_at(ranking, judgements, 10),
        metrics.average_precision(ranking, relevant),
        metrics.bpref(ranking, judgements, threshold),
        metrics.judged_at(ranking, judgements, 10),
        metrics.precision(ranking, relevant),
        metrics.recall(ranking, relevant),
        len(ranking),
    )


@dataclass
class Result:
    """What one system did on each query, in the order of the topics."""

    name: str
    topics: list[Topic]
    rankings: list[list[str]]
    measured: list[Measured]

    def mean(self, source: str | None = None) -> Measured:
        chosen = [
            measured
            for topic, measured in zip(self.topics, self.measured, strict=True)
            if source in (None, topic.source)
        ]
        return Measured(*(metrics.mean(values) for values in zip(*chosen, strict=True)))

    def values(self, metric: str) -> list[float]:
        return [getattr(measured, metric) for measured in self.measured]

    def curve(self, threshold: int) -> list[float]:
        """The interpolated precision at each level of recall, as the mean of the queries."""
        curves = [
            metrics.interpolated_precision(
                ranking, metrics.relevant_docs(topic.judgements, threshold)
            )
            for topic, ranking in zip(self.topics, self.rankings, strict=True)
        ]
        return [metrics.mean(values) for values in zip(*curves, strict=True)]


def with_relevant(topics: Sequence[Topic], threshold: int) -> list[Topic]:
    """The queries with a relevant document: the others have no recall."""
    return [
        topic for topic in topics if metrics.relevant_docs(topic.judgements, threshold)
    ]


def run(system: System, topics: Sequence[Topic], threshold: int = 1) -> Result:
    rankings = [system.search(topic.text) for topic in topics]
    return Result(
        system.name,
        list(topics),
        rankings,
        [
            measure(ranking, topic, threshold)
            for topic, ranking in zip(topics, rankings, strict=True)
        ],
    )


class Sweep(NamedTuple):
    """The nDCG@10 of BM25 on each query, for each pair of parameters."""

    values: dict[tuple[float, float], list[float]]

    def mean(self, pair: tuple[float, float], half: int | None = None) -> float:
        """The mean of all the queries, or of the ones with an even (0) or odd (1) place."""
        values = self.values[pair]
        return metrics.mean(values if half is None else values[half::2])

    def best(self, half: int | None = None) -> tuple[float, float]:
        return max(self.values, key=lambda pair: (self.mean(pair, half), pair))

    def held_out(self) -> tuple[list[tuple[float, float]], float]:
        """The pair chosen on each half of the queries, and the mean of what each one gives on the other
        half. The best value of a grid is optimistic: it was chosen on the queries that measure it."""
        chosen = [self.best(0), self.best(1)]
        count = len(next(iter(self.values.values())))
        total = sum(sum(self.values[chosen[1 - half]][half::2]) for half in (0, 1))
        return chosen, total / count


def sweep(
    index: Index,
    topics: Sequence[Topic],
    k1_values: Sequence[float] = K1_VALUES,
    b_values: Sequence[float] = B_VALUES,
) -> Sweep:
    statistics = Statistics(index)
    queries = [(query_terms(index, topic.text), topic.judgements) for topic in topics]
    values = {}
    for k1 in k1_values:
        for b in b_values:
            model = Bm25(statistics, k1, b)
            values[k1, b] = [
                metrics.ndcg_at(
                    [index.keys[doc] for doc, _ in rank(model.scores(terms), 10)],
                    judgements,
                    10,
                )
                for terms, judgements in queries
            ]
    return Sweep(values)
