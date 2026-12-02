"""The positional inverted index, in memory.

For each term the index has two lists of positive integers, both encoded:

- postings: for each document with the term, in order, the gap to the previous document and the number of
  occurrences (the term frequency, tf);
- positions: for each of those documents, the gap to the previous position of the term, starting again at
  each document.

Documents are numbered from 0 in the order of the collection; the gap of the first one is its number plus 1,
and the same holds for positions, so every number is at least 1. Ranking needs only the postings; phrases
need the positions too. IndexBuilder reads documents and Index answers.
"""

from array import array
from bisect import bisect_left
from collections import Counter
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass, field
from itertools import accumulate, pairwise
from typing import NamedTuple

from ptindex.analysis import Analyzer
from ptindex.codes import CODECS, Codec
from ptindex.text import fold_accents, split_piece

# The distance between the last token of a field and the first of the next one, so no phrase crosses them.
FIELD_GAP = 100
# An accented form is restored when the collection has it this many times more than the form without accents.
ACCENT_RATIO = 10


class TermInfo(NamedTuple):
    """Document frequency, collection frequency, and where the lists of the term are."""

    df: int
    cf: int
    postings_at: int
    postings_bytes: int
    positions_at: int
    positions_bytes: int


@dataclass(frozen=True)
class Postings:
    """The documents of a term, its frequency in each, and all its positions, one document after another."""

    docs: list[int]
    tfs: list[int]
    flat_positions: list[int] = field(default_factory=list)
    starts: list[int] = field(default_factory=list)

    def positions(self, doc: int) -> list[int]:
        """The positions of the term in a document; empty when it is not there."""
        at = bisect_left(self.docs, doc)
        if at == len(self.docs) or self.docs[at] != doc:
            return []
        return self.flat_positions[self.starts[at] : self.starts[at + 1]]

    def __iter__(self) -> Iterator[tuple[int, list[int]]]:
        for at, doc in enumerate(self.docs):
            yield doc, self.flat_positions[self.starts[at] : self.starts[at + 1]]


NOTHING = Postings([], [], [], [0])


@dataclass
class Index:
    analyzer: Analyzer
    codec_name: str
    field: str
    keys: list[str]
    lengths: list[int]
    terms: dict[str, TermInfo]
    postings_data: bytes
    positions_data: bytes
    accents: dict[str, str]

    @property
    def codec(self) -> Codec:
        return CODECS[self.codec_name]

    def __len__(self) -> int:
        return len(self.keys)

    @property
    def occurrences(self) -> int:
        """The number of indexed tokens: the sum of the lengths of the documents."""
        return sum(self.lengths)

    def df(self, term: str) -> int:
        info = self.terms.get(term)
        return info.df if info else 0

    def postings(self, term: str) -> Postings:
        """The documents and frequencies of a term, without its positions: what a ranking needs."""
        info = self.terms.get(term)
        if info is None:
            return NOTHING
        numbers = self.codec.decode(
            self.postings_data[
                info.postings_at : info.postings_at + info.postings_bytes
            ],
            2 * info.df,
        )
        docs = list(accumulate(numbers[::2], initial=-1))[1:]
        return Postings(docs, numbers[1::2])

    def positional(self, term: str) -> Postings:
        """The documents and frequencies of a term with its positions: what a phrase needs."""
        info = self.terms.get(term)
        if info is None:
            return NOTHING
        postings = self.postings(term)
        gaps = self.codec.decode(
            self.positions_data[
                info.positions_at : info.positions_at + info.positions_bytes
            ],
            info.cf,
        )
        starts = list(accumulate(postings.tfs, initial=0))
        flat: list[int] = []
        for start, end in pairwise(starts):
            flat.extend(list(accumulate(gaps[start:end], initial=-1))[1:])
        return Postings(postings.docs, postings.tfs, flat, starts)

    def recoded(self, codec_name: str) -> "Index":
        """The same index with its lists in another code."""
        codec = CODECS[codec_name]
        postings_data, positions_data = bytearray(), bytearray()
        terms = {}
        for term, info in self.terms.items():
            docs = self.codec.decode(
                self.postings_data[
                    info.postings_at : info.postings_at + info.postings_bytes
                ],
                2 * info.df,
            )
            positions = self.codec.decode(
                self.positions_data[
                    info.positions_at : info.positions_at + info.positions_bytes
                ],
                info.cf,
            )
            terms[term] = _append(codec, docs, positions, postings_data, positions_data)
        return Index(
            self.analyzer,
            codec_name,
            self.field,
            self.keys,
            self.lengths,
            terms,
            bytes(postings_data),
            bytes(positions_data),
            self.accents,
        )


def _append(
    codec: Codec,
    docs: Sequence[int],
    positions: Sequence[int],
    postings_data: bytearray,
    positions_data: bytearray,
) -> TermInfo:
    encoded_docs, encoded_positions = codec.encode(docs), codec.encode(positions)
    info = TermInfo(
        len(docs) // 2,
        len(positions),
        len(postings_data),
        len(encoded_docs),
        len(positions_data),
        len(encoded_positions),
    )
    postings_data += encoded_docs
    positions_data += encoded_positions
    return info


def accented_forms(written: Counter[str]) -> dict[str, str]:
    """For each word without accents, the accented form that the collection uses in its place, from the
    number of times each piece of text was written. "licitacao" gives "licitação"; "esta" gives nothing,
    because the collection has both "esta" and "está"."""
    forms: Counter[str] = Counter()
    for piece, count in written.items():
        for word, _, _, clitic in split_piece(piece):
            if not clitic and not word[0].isdigit():
                forms[word] += count
    best: dict[str, str] = {}
    for word, count in forms.items():
        if word.isascii():
            continue
        folded = fold_accents(word)
        if folded not in best or (count, word) > (forms[best[folded]], best[folded]):
            best[folded] = word
    return {
        folded: word
        for folded, word in sorted(best.items())
        if forms[word] >= ACCENT_RATIO * forms[folded]
    }


class IndexBuilder:
    def __init__(self, analyzer: Analyzer, field: str = "both") -> None:
        self.analyzer = analyzer
        self.field = field
        self.keys: list[str] = []
        self.lengths: list[int] = []
        self._docs: dict[str, array] = {}
        self._last_doc: dict[str, int] = {}
        self._positions: dict[str, array] = {}
        self._written: Counter[str] = Counter()

    def add(self, key: str, texts: Iterable[str]) -> None:
        """Index the texts of a document, one after the other, under its key."""
        doc = len(self.keys)
        here: dict[str, list[int]] = {}
        base = 0
        for text in texts:
            pieces = self.analyzer.pieces(text)
            self._written.update(pieces)
            terms = self.analyzer.terms(pieces)
            for position, term in enumerate(terms, base):
                if term is not None:
                    if term in here:
                        here[term].append(position)
                    else:
                        here[term] = [position]
            base += len(terms) + FIELD_GAP
        for term, positions in here.items():
            if term not in self._docs:
                self._docs[term] = array("I")
                self._positions[term] = array("I")
                self._last_doc[term] = -1
            self._docs[term].extend((doc - self._last_doc[term], len(positions)))
            self._last_doc[term] = doc
            previous = -1
            gaps = self._positions[term]
            for position in positions:
                gaps.append(position - previous)
                previous = position
        self.keys.append(key)
        self.lengths.append(sum(map(len, here.values())))

    def finish(self, codec_name: str = "vbyte") -> Index:
        codec = CODECS[codec_name]
        postings_data, positions_data = bytearray(), bytearray()
        terms = {
            term: _append(
                codec,
                self._docs[term],
                self._positions[term],
                postings_data,
                positions_data,
            )
            for term in sorted(self._docs)
        }
        return Index(
            self.analyzer,
            codec_name,
            self.field,
            self.keys,
            self.lengths,
            terms,
            bytes(postings_data),
            bytes(positions_data),
            accented_forms(self._written),
        )
