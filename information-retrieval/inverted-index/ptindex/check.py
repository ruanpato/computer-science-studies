"""Random queries answered twice, by the index and by the linear scan.

Half of the phrases are cut from a document, so they have at least one match, and half are terms drawn at
random, which often have none. Words are drawn from the documents too, so common ones come up more often.
"""

import random
from collections.abc import Sequence
from typing import NamedTuple

from ptindex.analysis import QueryTerm
from ptindex.index import Index
from ptindex.query import linear_scan, phrase, word


class Agreement(NamedTuple):
    words: int
    phrases: int
    with_matches: int
    matches: int
    differences: list[tuple[QueryTerm, ...]]


def random_query(
    texts: Sequence[Sequence[str | None]], rng: random.Random, words: int, cut: bool
) -> tuple[QueryTerm, ...]:
    """A query of that many terms: cut from a document, with the gaps of its stopwords, or put together."""
    while True:
        text = rng.choice(texts)
        kept = [p for p, term in enumerate(text) if term is not None]
        if len(kept) < words:
            continue
        if cut:
            at = rng.randrange(len(kept) - words + 1)
            places = kept[at : at + words]
            return tuple(
                QueryTerm(p - places[0], term)
                for p in places
                if (term := text[p]) is not None
            )
        terms = []
        for offset in range(words):
            other = rng.choice([t for t in rng.choice(texts) if t is not None] or kept)
            terms.append(QueryTerm(offset, str(other)))
        return tuple(terms)


def check(
    index: Index, texts: Sequence[Sequence[str | None]], queries: int, seed: int
) -> Agreement:
    rng = random.Random(seed)
    words = phrases = with_matches = total = 0
    differences = []
    for number in range(queries):
        length = 1 if number % 2 == 0 else rng.randint(2, 4)
        terms = random_query(texts, rng, length, cut=number % 4 == 1)
        if length == 1:
            words += 1
            found = word(index, terms[0].term)
        else:
            phrases += 1
            found = phrase(index, terms)
        with_matches += bool(found)
        total += sum(len(match.positions) for match in found)
        if found != linear_scan(texts, terms):
            differences.append(terms)
    return Agreement(words, phrases, with_matches, total, differences)
