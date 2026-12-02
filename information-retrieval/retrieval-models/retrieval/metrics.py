"""How good a ranking is, given which documents are relevant.

A ranking is a list of document keys, the best first. Judgements are the degree of relevance of the documents
that somebody judged: 0 is irrelevant, and a document that is missing was not judged. Binary metrics take as
relevant the documents with a degree of at least a threshold.

Unless a function says otherwise, a document that was not judged counts as irrelevant.
"""

import math
import random
from collections.abc import Mapping, Sequence

Judgements = Mapping[str, int]


def relevant_docs(judgements: Judgements, threshold: int = 1) -> set[str]:
    return {doc for doc, degree in judgements.items() if degree >= threshold}


def precision(retrieved: Sequence[str], relevant: set[str]) -> float:
    """The part of what was retrieved that is relevant; 0 when nothing was retrieved."""
    if not retrieved:
        return 0.0
    return sum(doc in relevant for doc in retrieved) / len(retrieved)


def recall(retrieved: Sequence[str], relevant: set[str]) -> float:
    """The part of what is relevant that was retrieved."""
    return sum(doc in relevant for doc in retrieved) / len(relevant)


def precision_at(ranking: Sequence[str], relevant: set[str], k: int) -> float:
    """The part of the first k places with a relevant document. A shorter ranking has empty places, which
    count as irrelevant."""
    return sum(doc in relevant for doc in ranking[:k]) / k


def average_precision(ranking: Sequence[str], relevant: set[str]) -> float:
    """The mean, over all the relevant documents, of the precision at the place of each one, with 0 for the
    ones that are not in the ranking. Its mean over the queries is MAP."""
    found, total = 0, 0.0
    for place, doc in enumerate(ranking, 1):
        if doc in relevant:
            found += 1
            total += found / place
    return total / len(relevant)


def reciprocal_rank(ranking: Sequence[str], relevant: set[str]) -> float:
    """1 divided by the place of the first relevant document, 0 when there is none."""
    return next(
        (1 / place for place, doc in enumerate(ranking, 1) if doc in relevant), 0.0
    )


def dcg(degrees: Sequence[int]) -> float:
    """The degrees of relevance, each divided by the base 2 logarithm of its place plus 1."""
    return sum(degree / math.log2(place + 1) for place, degree in enumerate(degrees, 1))


def ndcg_at(ranking: Sequence[str], judgements: Judgements, k: int) -> float:
    """The DCG of the first k documents divided by the DCG of the best possible order."""
    ideal = dcg(sorted(judgements.values(), reverse=True)[:k])
    found = dcg([judgements.get(doc, 0) for doc in ranking[:k]])
    return found / ideal if ideal else 0.0


RECALL_LEVELS = tuple(level / 10 for level in range(11))


def interpolated_precision(ranking: Sequence[str], relevant: set[str]) -> list[float]:
    """The precision at recall 0, 0.1, ... 1. At each level it is the highest precision at that recall or a
    higher one, so the curve never goes up."""
    points = []
    found = 0
    for place, doc in enumerate(ranking, 1):
        if doc in relevant:
            found += 1
            points.append((found, found / place))
    return [
        max(
            (p for r, p in points if r >= level * len(relevant) - 1e-9),
            default=0.0,
        )
        for level in RECALL_LEVELS
    ]


def judged_at(ranking: Sequence[str], judgements: Judgements, k: int) -> float:
    """The part of the first k documents that somebody judged. Where it is low, the metrics above say little,
    because most of what they count as irrelevant is only unknown."""
    top = ranking[:k]
    return sum(doc in judgements for doc in top) / len(top) if top else 0.0


def condensed(ranking: Sequence[str], judgements: Judgements) -> list[str]:
    """The ranking without the documents that were not judged. Any metric can then be computed on it."""
    return [doc for doc in ranking if doc in judgements]


def bpref(ranking: Sequence[str], judgements: Judgements, threshold: int = 1) -> float:
    """How seldom a document judged irrelevant comes before a relevant one. Documents that were not judged
    are ignored. With R relevant documents and N judged irrelevant, each relevant one that was retrieved adds
    1 minus the irrelevant ones before it, at most min(R, N), divided by min(R, N)."""
    relevant = relevant_docs(judgements, threshold)
    bound = min(len(relevant), len(judgements) - len(relevant))
    irrelevant = 0
    total = 0.0
    for doc in ranking:
        if doc in relevant:
            total += 1 - min(irrelevant, bound) / bound if bound else 1.0
        elif doc in judgements:
            irrelevant += 1
    return total / len(relevant)


def mean(values: Sequence[float]) -> float:
    return sum(values) / len(values)


def randomization_test(
    a: Sequence[float], b: Sequence[float], rounds: int = 10_000, seed: int = 106
) -> float:
    """The p-value of the difference between two systems measured on the same queries. If the systems were
    equal, each pair of values could as well be swapped; the p-value is how often a random choice of swaps
    gives a difference at least as large as the one found."""
    rng = random.Random(seed)
    differences = [x - y for x, y in zip(a, b, strict=True) if x != y]
    observed = abs(sum(differences))
    if not differences:
        return 1.0
    extreme = 0
    for _ in range(rounds):
        signs = rng.getrandbits(len(differences))
        total = 0.0
        for value in differences:
            total += value if signs & 1 else -value
            signs >>= 1
        extreme += abs(total) >= observed - 1e-12
    return (extreme + 1) / (rounds + 1)
