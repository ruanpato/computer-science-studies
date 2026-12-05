"""The passages closest to a query. All vectors have length 1, so that the cosine is the product of two of them.

Exact      multiplies the query by every passage.
Approximate groups the passages with k-means and looks only into the groups whose centres are closest to the query. It can
           miss a passage that is on the other side of a border.
"""

from dataclasses import dataclass
from typing import Protocol

import numpy as np
from clusters.kmeans import lloyd, plus_plus

from dense.vectors import cosine, unit

Found = list[
    tuple[int, float]
]  # the numbers of the passages and their cosines, the best first


class Searcher(Protocol):
    def search(self, query: np.ndarray, count: int) -> Found: ...


def best(scores: np.ndarray, count: int) -> np.ndarray:
    """The places of the highest scores, the best first. Equal scores follow the order of the passages."""
    count = min(count, len(scores))
    if count == 0:
        return np.empty(0, dtype=int)
    least = np.partition(scores, len(scores) - count)[len(scores) - count]
    some = np.flatnonzero(scores >= least)
    return some[np.lexsort((some, -scores[some]))][:count]


def loops(rows: np.ndarray, query: np.ndarray, count: int) -> Found:
    """The search by the definition, one passage after the other: the reference of the tests."""
    scored = [(i, cosine(row, query)) for i, row in enumerate(rows.tolist())]
    return sorted(scored, key=lambda item: (-item[1], item[0]))[:count]


@dataclass
class Exact:
    rows: np.ndarray

    def scores(self, query: np.ndarray) -> np.ndarray:
        return self.rows @ query

    def search(self, query: np.ndarray, count: int) -> Found:
        scores = self.scores(query)
        return [(int(i), float(scores[i])) for i in best(scores, count)]


class Approximate:
    """An inverted file: the passages of each group stand together in memory, and `starts` says where each group begins."""

    def __init__(
        self,
        rows: np.ndarray,
        groups: int,
        probes: int = 1,
        seed: int = 0,
        learn_from: int = 5000,
        rounds: int = 15,
    ) -> None:
        """The centres are learned from some of the passages, which is enough to place them, and then every passage goes to the
        closest one. A centre has length 1 too."""
        rng = np.random.default_rng(seed)
        some = rows[np.sort(rng.permutation(len(rows))[:learn_from])].astype(float)
        self.centres = unit(
            lloyd(some, plus_plus(some, groups, rng), rounds).centres
        ).astype(np.float32)
        group = np.argmax(rows @ self.centres.T, axis=1)
        self.order = np.argsort(group, kind="stable")
        self.rows = rows[self.order]
        self.starts = np.searchsorted(group[self.order], np.arange(groups + 1))
        self.probes = probes

    def candidates(self, query: np.ndarray) -> list[slice]:
        """Where the passages of the closest groups are."""
        return [
            slice(int(self.starts[group]), int(self.starts[group + 1]))
            for group in best(self.centres @ query, self.probes)
        ]

    def search(self, query: np.ndarray, count: int) -> Found:
        parts = self.candidates(query)
        scores = np.concatenate([self.rows[part] @ query for part in parts])
        numbers = np.concatenate([self.order[part] for part in parts])
        return sorted(
            ((int(numbers[i]), float(scores[i])) for i in best(scores, count)),
            key=lambda item: (-item[1], item[0]),
        )


def recall(found: Found, right: Found) -> float:
    """The share of the exact answer that another search found."""
    return len({i for i, _ in found} & {i for i, _ in right}) / len(right)
