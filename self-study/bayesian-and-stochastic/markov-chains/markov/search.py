"""BM25 with a signal that does not depend on the query: the PageRank of the document.

The index, the terms of the query and BM25 come from the works of information-retrieval. The documents are the
acts of the invented gazette of Brejo, and graphs/brejo.txt says which act cites which.
"""

import math
import sys
from pathlib import Path
from typing import NamedTuple

import numpy as np

RETRIEVAL = Path(__file__).resolve().parents[4] / "information-retrieval"
for folder in ("inverted-index", "retrieval-models"):
    if str(RETRIEVAL / folder) not in sys.path:
        sys.path.insert(0, str(RETRIEVAL / folder))

import ptindex.cli
from ptindex.index import Index
from retrieval.models import Bm25, Statistics, query_terms

from markov.pagerank import Graph


class Hit(NamedTuple):
    act: str
    bm25: float
    pagerank: float
    link_score: float  # weight * ln(N * PageRank)
    score: float


def gazette_index() -> Index:
    return ptindex.cli.sample_index()


def search(
    index: Index, graph: Graph, scores: np.ndarray, query: str, weight: float
) -> list[Hit]:
    """The acts with some term of the query, by BM25 + weight * ln(N * PageRank), the best first.

    N * PageRank is 1 for a page with the average score, so such a page keeps its BM25. The logarithm keeps the
    few pages with many links from deciding every query alone. The weight is in the units of BM25.
    """
    if weight < 0:
        raise ValueError(f"the weight must be 0 or more, not {weight:g}")
    terms = query_terms(index, query)
    if not terms:
        raise ValueError(
            "the query has no word that the index keeps; write other words"
        )
    hits = []
    for doc, bm25 in Bm25(Statistics(index)).scores(terms).items():
        act = index.keys[doc]
        value = float(scores[graph.index(act)])
        link_score = weight * math.log(len(graph) * value)
        hits.append(Hit(act, bm25, value, link_score, bm25 + link_score))
    return sorted(hits, key=lambda hit: (-hit.score, hit.act))
