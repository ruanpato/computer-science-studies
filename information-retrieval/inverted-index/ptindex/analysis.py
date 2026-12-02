"""The analyser: from a Portuguese text to the terms of the index, each at its position.

Every token takes a position, also the ones that are not indexed, so that a phrase with a stopword in the
middle still has its words at the right distance: in "restos a pagar" the term of "pagar" is two positions
after the term of "restos".
"""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

from ptindex.rslp import Stemmer, read_rules
from ptindex.stopwords import read_stopwords
from ptindex.text import PIECE, Token, fold_accents, normalize, split_piece, tokenize


class Analysed(NamedTuple):
    """A token with its term, or with None and the reason why it has no term."""

    token: Token
    term: str | None
    reason: str


class QueryTerm(NamedTuple):
    offset: int
    term: str


@dataclass(frozen=True)
class Query:
    """The terms of a query, with their distance to the first one, the words that were ignored and the
    ones that got their accents back."""

    text: str
    terms: tuple[QueryTerm, ...]
    ignored: tuple[str, ...]
    restored: tuple[tuple[str, str], ...]


class Analyzer:
    """Stopwords and stemmer are optional: without them the terms are the words, without accents."""

    def __init__(
        self,
        stopwords: frozenset[str] = frozenset(),
        stemmer: Stemmer | None = None,
    ) -> None:
        self.stopwords = stopwords
        self.stemmer = stemmer
        self._pieces: dict[str, tuple[str | None, ...]] = {}

    def analyse_word(self, word: str, clitic: bool = False) -> tuple[str | None, str]:
        """The term of a token, or None and the reason."""
        if clitic:
            return None, "clitic"
        if word in self.stopwords:
            return None, "stopword"
        if self.stemmer and word[0].isalpha():
            word = self.stemmer.stem(word)
        return fold_accents(word), ""

    def _piece(self, piece: str) -> tuple[str | None, ...]:
        terms = tuple(
            self.analyse_word(word, clitic)[0]
            for word, _, _, clitic in split_piece(piece)
        )
        self._pieces[piece] = terms
        return terms

    def pieces(self, text: str) -> list[str]:
        return PIECE.findall(normalize(text))

    def terms(self, pieces: list[str]) -> list[str | None]:
        """The term at each position of a text cut into pieces, or None where the token is not indexed.
        Each distinct piece is analysed once."""
        known = self._pieces
        terms: list[str | None] = []
        for piece in pieces:
            found = known.get(piece)
            terms.extend(self._piece(piece) if found is None else found)
        return terms

    def analyse(self, text: str) -> list[Analysed]:
        """The same terms with their tokens, to show them."""
        return [
            Analysed(token, *self.analyse_word(token.text, token.clitic))
            for token in tokenize(normalize(text))
        ]

    def query(self, text: str, accents: Mapping[str, str] | None = None) -> Query:
        """The terms of a query. accents maps a word typed without accents to the accented form that the
        collection uses, so that "licitacao" is stemmed as "licitação"."""
        terms: list[QueryTerm] = []
        ignored: list[str] = []
        restored: list[tuple[str, str]] = []
        first = 0
        for position, token in enumerate(tokenize(normalize(text))):
            word = token.text
            if accents and not token.clitic and word in accents:
                word = accents[word]
                restored.append((token.text, word))
            term, _ = self.analyse_word(word, token.clitic)
            if term is None:
                ignored.append(token.text)
                continue
            if not terms:
                first = position
            terms.append(QueryTerm(position - first, term))
        return Query(text, tuple(terms), tuple(ignored), tuple(restored))


def read_analyzer(rules: Path | None = None, stopwords: Path | None = None) -> Analyzer:
    return Analyzer(
        read_stopwords(stopwords) if stopwords else frozenset(),
        Stemmer(read_rules(rules)) if rules else None,
    )
