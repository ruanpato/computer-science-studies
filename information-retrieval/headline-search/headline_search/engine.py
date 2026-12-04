"""Ranked answers over a collection of headlines, also while the query is being typed.

A query is a list of groups of terms. A finished word is a group of one term, and the answer is the one of the
models of retrieval. The last word, while it is being typed, is a group with every term whose words start with
what is there: "capi" stands for "capivara" and "capivaras". BM25 takes such a group as one term, whose frequency
in a headline is the sum of the frequencies of its members and whose document frequency is the number of headlines
with at least one of them.
"""

import math
import re
from bisect import bisect_left
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, field
from functools import cached_property
from typing import NamedTuple

from ptindex.analysis import Analyzer
from ptindex.cli import build_index
from ptindex.index import Index
from ptindex.query import EmptyQuery
from ptindex.terminal import Style
from ptindex.text import fold_accents, normalize
from retrieval.models import (
    Bm25,
    Contribution,
    Model,
    Statistics,
    TfIdf,
    query_terms,
    rank,
)

from headline_search.collection import Headline
from headline_search.similar import Folded, fold, term_sets

# The last word of a query, when nothing comes after it: letters only, after a space, a hyphen or another sign.
UNFINISHED = re.compile(r"(?:^|(?<=[^\w]))[^\W\d_]+$")
SHORTEST_PREFIX = 2
DEPTH = 1000
MODELS = ("bm25", "tf-idf")


class Group(NamedTuple):
    """The terms that one word of the query stands for, and the words typed or found for it."""

    label: str
    terms: tuple[str, ...]


class Answer(NamedTuple):
    """The results to show, how many headlines matched, the groups of the query, the words that got an accent
    back, and the words that the unfinished one may become."""

    results: list[Folded]
    count: int
    groups: list[Group]
    restored: tuple[tuple[str, str], ...]
    completions: list[str]

    @property
    def terms(self) -> set[str]:
        return {term for group in self.groups for term in group.terms}


@dataclass
class Engine:
    headlines: list[Headline]
    index: Index
    model: str = "bm25"
    folding: bool = True
    statistics: Statistics = field(init=False)

    def __post_init__(self) -> None:
        if [headline.key for headline in self.headlines] != self.index.keys:
            raise ValueError("the index is not of these headlines")
        self.statistics = Statistics(self.index)

    @classmethod
    def of(cls, headlines: list[Headline], analyzer: Analyzer) -> "Engine":
        documents = [headline.document for headline in headlines]
        return cls(headlines, build_index(analyzer, documents, "statement"))

    @cached_property
    def bm25(self) -> Bm25:
        return Bm25(self.statistics)

    @cached_property
    def sets(self) -> list[frozenset[str]]:
        return term_sets(self.index)

    @cached_property
    def words(self) -> list[tuple[str, str, str]]:
        """Every indexed word of the headlines: without accents, as written, and its term, in this order."""
        found = {
            (fold_accents(token.text), token.text, term)
            for headline in self.headlines
            for token, term, _ in self.index.analyzer.analyse(headline.text)
            if term is not None
        }
        return sorted(found)

    def starting_with(self, prefix: str) -> list[tuple[str, str, str]]:
        wanted = fold_accents(normalize(prefix).lower())
        at = bisect_left(self.words, (wanted, "", ""))
        found = []
        while at < len(self.words) and self.words[at][0].startswith(wanted):
            found.append(self.words[at])
            at += 1
        return found

    def groups(self, text: str, typing: bool) -> tuple[list[Group], list[str]]:
        """The groups of a query. With typing, its last word may still get more letters."""
        match = UNFINISHED.search(text) if typing else None
        if not match or len(match.group()) < SHORTEST_PREFIX:
            return [Group(t, (t,)) for t in query_terms(self.index, text)], []
        groups = [
            Group(t, (t,)) for t in query_terms(self.index, text[: match.start()])
        ]
        words = self.starting_with(match.group())
        terms = {term for _, _, term in words}
        # The word as it is may be there in another form, such as a plural that no headline has.
        whole = set(query_terms(self.index, match.group()))
        terms |= whole & self.index.terms.keys() or (set() if terms else whole)
        if terms:
            label = match.group() + "..." if len(terms) > 1 else min(terms)
            groups.append(Group(label, tuple(sorted(terms))))
        return groups, [word for _, word, _ in words]

    def frequencies(self, group: Group) -> dict[int, int]:
        """The occurrences of the terms of a group in each headline that has some."""
        found: Counter[int] = Counter()
        for term in group.terms:
            postings = self.statistics.postings(term)
            found.update(dict(zip(postings.docs, postings.tfs, strict=True)))
        return found

    def idf(self, df: int) -> float:
        return math.log(1 + (len(self.index) - df + 0.5) / (df + 0.5))

    def group_scores(self, groups: Sequence[Group]) -> dict[int, float]:
        scores: dict[int, float] = {}
        for group, count in Counter(groups).items():
            frequencies = self.frequencies(group)
            factor = count * self.idf(len(frequencies)) * (self.bm25.k1 + 1)
            for doc, tf in frequencies.items():
                part = factor * tf / (tf + self.bm25.discounts[doc])
                scores[doc] = scores.get(doc, 0.0) + part
        return scores

    def explain(self, groups: Sequence[Group], doc: int) -> list[Contribution]:
        """What each group adds to the score of a headline in BM25."""
        parts = []
        for group, count in Counter(groups).items():
            frequencies = self.frequencies(group)
            tf = frequencies.get(doc, 0)
            idf = self.idf(len(frequencies))
            part = tf * (self.bm25.k1 + 1) / (tf + self.bm25.discounts[doc])
            parts.append(
                Contribution(group.label, len(frequencies), tf, idf, count * idf * part)
            )
        return parts

    def search(self, text: str, limit: int = 10, typing: bool = False) -> Answer:
        """Raises EmptyQuery when nothing of the text is indexed. An unfinished query is ranked by BM25."""
        groups, completions = self.groups(text, typing)
        if not groups:
            raise EmptyQuery(text)
        if typing:
            scores = self.group_scores(groups)
        else:
            model: Model = self.bm25 if self.model == "bm25" else TfIdf(self.statistics)
            scores = model.scores([group.terms[0] for group in groups])
        ranking = rank(scores, DEPTH)
        if self.folding:
            results = fold(ranking, self.sets, limit)
        else:
            results = [Folded(doc, score, []) for doc, score in ranking[:limit]]
        query = self.index.analyzer.query(text, self.index.accents)
        return Answer(results, len(scores), groups, query.restored, completions)

    def marked(self, doc: int, terms: set[str], style: Style, width: int = 0) -> str:
        """A headline with the words of the query marked, cut at a width when one is given."""
        text = normalize(self.headlines[doc].text)
        shown, room, at = "", width or len(text) * 2 + 1, 0
        pieces: list[tuple[str, bool]] = []
        for token, term, _ in self.index.analyzer.analyse(text):
            if term in terms and token.start >= at:
                pieces += [
                    (text[at : token.start], False),
                    (text[token.start : token.end], True),
                ]
                at = token.end
        pieces.append((text[at:], False))
        brackets = 0 if style.enabled else 2
        if sum(len(piece) + brackets * mark for piece, mark in pieces) <= room:
            return "".join(self._piece(piece, mark, style) for piece, mark in pieces)
        room -= 3
        for piece, mark in pieces:
            space = room - brackets * mark
            if len(piece) > space:
                return shown + self._piece(piece[: max(space, 0)], mark, style) + "..."
            shown += self._piece(piece, mark, style)
            room = space - len(piece)
        return shown + "..."

    @staticmethod
    def _piece(piece: str, mark: bool, style: Style) -> str:
        if not mark or not piece:
            return piece
        return style.yellow(piece) if style.enabled else f"[{piece}]"
