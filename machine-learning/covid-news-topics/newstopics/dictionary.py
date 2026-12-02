"""The dictionary and the document-word matrix.

A word enters the dictionary when it is in at least min_documents documents and in at most max_share of them:
a word of a handful of documents says nothing about a topic, and one that is nearly everywhere (say, covid-19)
says nothing about the difference between topics.
"""

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from scipy import sparse

from newstopics.documents import Document

MIN_DOCUMENTS = 10
MAX_SHARE = 0.5


@dataclass(frozen=True)
class Dictionary:
    words: list[str]
    index: dict[str, int]
    document_frequency: np.ndarray
    rare: int
    common: list[tuple[str, int]]


def build_dictionary(
    documents: Sequence[Document],
    min_documents: int = MIN_DOCUMENTS,
    max_share: float = MAX_SHARE,
) -> Dictionary:
    frequency: Counter = Counter()
    for document in documents:
        frequency.update({word for part in document.parts for word in part})
    limit = max_share * len(documents)
    words = sorted(w for w, n in frequency.items() if min_documents <= n <= limit)
    if not words:
        raise ValueError(
            f"no word is in at least {min_documents} documents and at most {max_share:.0%} of them"
        )
    common = [(w, n) for w, n in frequency.items() if n > limit]
    return Dictionary(
        words,
        {word: i for i, word in enumerate(words)},
        np.array([frequency[w] for w in words]),
        sum(1 for n in frequency.values() if n < min_documents),
        sorted(common, key=lambda item: (-item[1], item[0])),
    )


def count_matrix(
    documents: Sequence[Document], dictionary: Dictionary
) -> sparse.csr_array:
    """How many times each word (column) is in each document (row); words out of the dictionary are ignored."""
    rows, columns = [], []
    for d, document in enumerate(documents):
        for part in document.parts:
            for word in part:
                w = dictionary.index.get(word)
                if w is not None:
                    rows.append(d)
                    columns.append(w)
    matrix = sparse.coo_array(
        (np.ones(len(rows), dtype=np.int64), (rows, columns)),
        shape=(len(documents), len(dictionary.words)),
    ).tocsr()
    matrix.sum_duplicates()
    return matrix
