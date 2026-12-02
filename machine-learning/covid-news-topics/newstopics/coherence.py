"""How well the words of a topic go together, measured on the collection itself.

NPMI coherence, the measure the number of topics is chosen with: a window of 10 tokens slides over each field
one token at a time, P(a) is the share of windows that hold a and P(a, b) the share that hold both, and

    NPMI(a, b) = log (P(a, b) / (P(a) P(b))) / -log P(a, b)

The coherence of a topic is the mean over the pairs of its 10 words, from -1 (they never share a window) to
1 (none comes without the others). A field shorter than the window is one window.

UMass coherence is computed beside it, from the documents that hold the words: the mean over the pairs, a
with more weight than b, of log ((D(a, b) + 1) / D(a)).
"""

from collections.abc import Iterable, Sequence

import numpy as np
from scipy import sparse

from newstopics.documents import Document

WINDOW = 10


class Cooccurrence:
    """The windows, or the documents, that hold each word and each pair of some words."""

    def __init__(self, words: Iterable[str], total: int, counts: np.ndarray) -> None:
        self.index = {word: i for i, word in enumerate(words)}
        self.total = total
        self.counts = counts

    def single(self, word: str) -> int:
        i = self.index[word]
        return int(self.counts[i, i])

    def pair(self, a: str, b: str) -> int:
        return int(self.counts[self.index[a], self.index[b]])


def _gram(
    rows: Sequence[np.ndarray],
    columns: Sequence[np.ndarray],
    units: int,
    words: list[str],
) -> Cooccurrence:
    row = np.concatenate(rows) if rows else np.zeros(0, dtype=np.int64)
    column = np.concatenate(columns) if columns else np.zeros(0, dtype=np.int64)
    holds = sparse.coo_array(
        (np.ones(len(row), dtype=np.int64), (row, column)), shape=(units, len(words))
    ).tocsr()
    holds.sum_duplicates()
    holds.data[:] = 1
    return Cooccurrence(words, units, (holds.T @ holds).toarray())


def window_counts(
    documents: Iterable[Document], words: Iterable[str], window: int = WINDOW
) -> Cooccurrence:
    """Count the sliding windows that hold each of the words, and each pair of them."""
    words = sorted(set(words))
    index = {word: i for i, word in enumerate(words)}
    rows, columns = [], []
    units = 0
    for document in documents:
        for part in document.parts:
            if not part:
                continue
            last = max(len(part) - window, 0)
            hits = [(p, index[w]) for p, w in enumerate(part) if w in index]
            if hits:
                place, column = np.array(hits, dtype=np.int64).T
                starts = place[:, None] - np.arange(window)
                inside = (starts >= 0) & (starts <= last)
                rows.append(units + starts[inside])
                columns.append(np.broadcast_to(column[:, None], starts.shape)[inside])
            units += last + 1
    return _gram(rows, columns, units, words)


def document_counts(
    documents: Sequence[Document], words: Iterable[str]
) -> Cooccurrence:
    """Count the documents that hold each of the words, and each pair of them."""
    words = sorted(set(words))
    index = {word: i for i, word in enumerate(words)}
    rows, columns = [], []
    for d, document in enumerate(documents):
        held = {index[w] for part in document.parts for w in part if w in index}
        rows.append(np.full(len(held), d, dtype=np.int64))
        columns.append(np.array(sorted(held), dtype=np.int64))
    return _gram(rows, columns, len(documents), words)


def pair_npmi(both: int, first: int, second: int, total: int) -> float:
    """NPMI from the counts of windows: -1 for a pair that never shares one, its limit."""
    if both == 0:
        return -1.0
    if both == total:
        return 1.0
    return float(np.log(both * total / (first * second)) / np.log(total / both))


def npmi_coherence(words: Sequence[str], counts: Cooccurrence) -> float:
    values = [
        pair_npmi(counts.pair(a, b), counts.single(a), counts.single(b), counts.total)
        for i, a in enumerate(words)
        for b in words[i + 1 :]
    ]
    return float(np.mean(values))


def umass_coherence(words: Sequence[str], counts: Cooccurrence) -> float:
    values = [
        np.log((counts.pair(a, b) + 1) / counts.single(a))
        for i, a in enumerate(words)
        for b in words[i + 1 :]
    ]
    return float(np.mean(values))
