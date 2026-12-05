"""The search by words, by vectors and by both on the queries of a collection, with the runs and the metrics of retrieval."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

import numpy as np
from retrieval import metrics
from retrieval.experiment import System
from retrieval.models import Bm25, Statistics, query_terms, rank
from retrieval.topics import Topic

from dense.fusion import reciprocal_ranks, weighted
from dense.passages import Collection
from dense.search import Exact, best
from dense.vectors import Embedder

WEIGHTS = tuple(round(0.1 * i, 1) for i in range(11))
DEPTH = 1000  # the places of a ranking that are measured, as in the work of BM25


@dataclass
class Engine:
    """Every search over one collection. The vector of a query is computed once for each way of making it."""

    collection: Collection
    bm25: Bm25
    embedders: dict[str, Embedder] = field(default_factory=dict)
    rows: dict[str, np.ndarray] = field(default_factory=dict)
    _queries: dict[tuple[str, str], np.ndarray] = field(default_factory=dict)

    @classmethod
    def of(cls, collection: Collection) -> "Engine":
        return cls(collection, Bm25(Statistics(collection.index)))

    def add(
        self, name: str, embedder: Embedder, rows: np.ndarray | None = None
    ) -> None:
        self.embedders[name] = embedder
        self.rows[name] = (
            embedder.embed([p.text for p in self.collection.passages])
            if rows is None
            else rows
        )

    def query(self, name: str, text: str) -> np.ndarray:
        if (name, text) not in self._queries:
            self._queries[name, text] = self.embedders[name].embed([text])[0]
        return self._queries[name, text]

    def term_scores(self, text: str) -> np.ndarray:
        """The score of BM25 for each passage, 0 for those without a term of the query."""
        scores = np.zeros(len(self.collection))
        found = self.bm25.scores(query_terms(self.collection.index, text))
        scores[list(found)] = list(found.values())
        return scores

    def cosines(self, name: str, text: str) -> np.ndarray:
        return Exact(self.rows[name]).scores(self.query(name, text))

    def by_terms(self, text: str, count: int) -> list[int]:
        """The passages with some term of the query, and no others."""
        terms = query_terms(self.collection.index, text)
        return [number for number, _ in rank(self.bm25.scores(terms), count)]

    def by_vectors(self, name: str, text: str, count: int) -> list[int]:
        """The closest passages. There is always a closest one, so this search never comes back empty, unless it knows no word
        of the query."""
        if not self.query(name, text).any():
            return []
        return best(self.cosines(name, text), count).tolist()

    def by_weight(self, name: str, text: str, count: int, weight: float) -> list[int]:
        scores = weighted(self.term_scores(text), self.cosines(name, text), weight)
        return best(scores, count).tolist()

    def by_ranks(self, name: str, text: str, count: int) -> list[int]:
        lists = (self.by_terms(text, DEPTH), self.by_vectors(name, text, DEPTH))
        scores = reciprocal_ranks(lists, len(self.collection))
        return [int(i) for i in best(scores, count) if scores[i] > 0]

    def system(
        self, name: str, search: Callable[[str, int], list[int]], depth: int = DEPTH
    ) -> System:
        keys = self.collection.index.keys
        return System(name, lambda text: [keys[i] for i in search(text, depth)])


@dataclass(frozen=True)
class WeightSweep:
    """The nDCG@10 of each query for each weight of the cosines."""

    values: dict[float, list[float]]

    def mean(self, weight: float) -> float:
        return metrics.mean(self.values[weight])

    def chosen(self, half: int) -> float:
        """The best weight for the queries in the even (0) or odd (1) places."""
        return max(self.values, key=lambda w: (metrics.mean(self.values[w][half::2]), -w))  # fmt: skip

    def held_out(self) -> float:
        """The mean when the weight of each half of the queries is the one that the other half chose."""
        total = sum(sum(self.values[self.chosen(1 - h)][h::2]) for h in (0, 1))
        return total / len(next(iter(self.values.values())))


def sweep(engine: Engine, name: str, topics: Sequence[Topic]) -> WeightSweep:
    keys = engine.collection.index.keys
    values: dict[float, list[float]] = {weight: [] for weight in WEIGHTS}
    for topic in topics:
        terms, cosines = engine.term_scores(topic.text), engine.cosines(name, topic.text)  # fmt: skip
        for weight in WEIGHTS:
            found = best(weighted(terms, cosines, weight), 10)
            ranking = [keys[i] for i in found]
            values[weight].append(metrics.ndcg_at(ranking, topic.judgements, 10))
    return WeightSweep(values)
