"""Bigrams: pairs of neighbouring lemmas that come together far more often than chance.

A pair (a, b) with n_ab occurrences, between words with n_a and n_b, in a collection of N tokens, has

    PMI(a, b)  = log (n_ab N / (n_a n_b))          how many times more than by chance, as a logarithm
    NPMI(a, b) = PMI(a, b) / log (N / n_ab)        the same from -1 to 1: 1 when they only come together

A pair that occurs at least min_count times with an NPMI of at least threshold becomes one token, a_b. The
collection was processed without stopwords, so neighbours here may have had a stopword between them.
"""

import math
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import pairwise

from newstopics.documents import Document

JOINER = "_"
MIN_COUNT = 20
THRESHOLD = 0.5


@dataclass(frozen=True)
class Phrase:
    first: str
    second: str
    count: int
    npmi: float

    @property
    def token(self) -> str:
        return self.first + JOINER + self.second


def npmi(pair: int, first: int, second: int, tokens: int) -> float:
    """The NPMI of a pair seen pair times between words seen first and second times, in tokens tokens."""
    if pair == 0:
        return -1.0
    if pair == tokens:
        return 1.0
    return math.log(pair * tokens / (first * second)) / math.log(tokens / pair)


def find_phrases(
    documents: Iterable[Document],
    min_count: int = MIN_COUNT,
    threshold: float = THRESHOLD,
) -> list[Phrase]:
    """The phrases of the documents, the highest NPMI first, ties in alphabetical order."""
    words: Counter = Counter()
    pairs: Counter = Counter()
    for document in documents:
        for part in document.parts:
            words.update(part)
            pairs.update(pairwise(part))
    tokens = words.total()
    found = []
    for (a, b), n in pairs.items():
        if n >= min_count and a != b:
            score = npmi(n, words[a], words[b], tokens)
            if score >= threshold:
                found.append(Phrase(a, b, n, score))
    return sorted(found, key=lambda p: (-p.npmi, p.first, p.second))


def join(part: Sequence[str], scores: dict[tuple[str, str], float]) -> list[str]:
    """The tokens of a part with its phrases joined, from left to right.

    Where two phrases overlap (a b and b c), the one with the higher NPMI wins, and the left one a tie.
    """
    out = []
    i = 0
    while i < len(part):
        here = scores.get((part[i], part[i + 1])) if i + 1 < len(part) else None
        if here is not None:
            after = (
                scores.get((part[i + 1], part[i + 2])) if i + 2 < len(part) else None
            )
            if after is None or after <= here:
                out.append(part[i] + JOINER + part[i + 1])
                i += 2
                continue
        out.append(part[i])
        i += 1
    return out


def join_documents(
    documents: Iterable[Document], phrases: Iterable[Phrase]
) -> list[Document]:
    scores = {(p.first, p.second): p.npmi for p in phrases}
    return [
        Document(d.key, d.date, tuple(tuple(join(part, scores)) for part in d.parts))
        for d in documents
    ]
