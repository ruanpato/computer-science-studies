"""Words and phrases answered from the index, and the linear scan they are checked against."""

from collections.abc import Iterable, Sequence
from typing import NamedTuple

from ptindex.analysis import Analyzer, Query, QueryTerm
from ptindex.index import FIELD_GAP, Index


class Match(NamedTuple):
    """A document, by its number, and the positions where the word or the phrase starts."""

    doc: int
    positions: list[int]


class EmptyQuery(Exception):
    def __init__(self, text: str) -> None:
        super().__init__(
            f'"{text}" has only words that are not indexed (stopwords or punctuation); '
            "add a word with content"
        )


def phrase(index: Index, terms: Sequence[QueryTerm]) -> list[Match]:
    """The documents that have every term at its distance from the first one.

    The postings of the terms are intersected from the shortest to the longest, and in the documents that
    remain, the positions of each term, moved back by its distance, are intersected too."""
    if not terms:
        return []
    distinct = {term for _, term in terms}
    if any(term not in index.terms for term in distinct):
        return []
    by_length = sorted(distinct, key=lambda term: (index.terms[term].df, term))
    lists = {term: index.positional(term) for term in by_length}
    candidates = set(lists[by_length[0]].docs)
    for term in by_length[1:]:
        candidates.intersection_update(lists[term].docs)
    ordered = sorted(terms, key=lambda t: index.terms[t.term].df)
    matches = []
    for doc in sorted(candidates):
        starts = {p - ordered[0].offset for p in lists[ordered[0].term].positions(doc)}
        for offset, term in ordered[1:]:
            starts.intersection_update(p - offset for p in lists[term].positions(doc))
            if not starts:
                break
        if starts:
            matches.append(Match(doc, sorted(starts)))
    return matches


def word(index: Index, term: str) -> list[Match]:
    return [Match(doc, positions) for doc, positions in index.positional(term)]


def lookup(index: Index, text: str) -> tuple[Query, list[Match]]:
    """A word or a phrase, as typed. Raises EmptyQuery when nothing of it is indexed."""
    query = index.analyzer.query(text, index.accents)
    if not query.terms:
        raise EmptyQuery(text)
    if len(query.terms) == 1:
        return query, word(index, query.terms[0].term)
    return query, phrase(index, query.terms)


def analysed_texts(
    analyzer: Analyzer, documents: Iterable[Iterable[str]]
) -> list[list[str | None]]:
    """The term at each position of every document: what the linear scan reads."""
    scanned = []
    for texts in documents:
        terms: list[str | None] = []
        for text in texts:
            if terms:
                terms.extend([None] * FIELD_GAP)
            terms.extend(analyzer.terms(analyzer.pieces(text)))
        scanned.append(terms)
    return scanned


def linear_scan(
    documents: Sequence[Sequence[str | None]], terms: Sequence[QueryTerm]
) -> list[Match]:
    """The same answer as phrase() and word(), found by reading every document from start to end."""
    (_, first), *rest = terms
    matches = []
    for doc, text in enumerate(documents):
        starts = [
            start
            for start, term in enumerate(text)
            if term == first
            and all(
                start + offset < len(text) and text[start + offset] == other
                for offset, other in rest
            )
        ]
        if starts:
            matches.append(Match(doc, starts))
    return matches
