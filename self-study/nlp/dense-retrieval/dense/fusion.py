"""One order out of the scores of BM25 and of the cosines, in two ways."""

from collections.abc import Sequence

import numpy as np

RRF_CONSTANT = 60


def scaled(scores: np.ndarray) -> np.ndarray:
    """From 0, the lowest score of the query, to 1, the highest: BM25 has no upper limit, and the cosines of a model stay in a
    narrow band."""
    low, high = scores.min(), scores.max()
    return (scores - low) / (high - low) if high > low else np.zeros(len(scores))


def weighted(terms: np.ndarray, cosines: np.ndarray, weight: float) -> np.ndarray:
    """weight x cosines + (1 - weight) x BM25, both scaled. 0 is the order of BM25 alone, and 1 that of the cosines."""
    return weight * scaled(cosines) + (1 - weight) * scaled(terms)


def reciprocal_ranks(
    rankings: Sequence[Sequence[int]], count: int, constant: int = RRF_CONSTANT
) -> np.ndarray:
    """Reciprocal rank fusion: each list gives 1 / (constant + place) to each of its passages. Only the places count, so there
    is nothing to scale and nothing to choose."""
    total = np.zeros(count)
    for ranking in rankings:
        for place, number in enumerate(ranking, 1):
            total[number] += 1 / (constant + place)
    return total
