"""Bag-of-words and TF-IDF features as SciPy sparse matrices, one row per text and one column per term.

The definitions are those of scikit-learn's CountVectorizer and TfidfVectorizer with their defaults, so the
tests can compare the matrices entry by entry:

- the vocabulary holds the terms of the training texts that appear in at least min_df of them, in
  alphabetical order; a term outside it is ignored when other texts are transformed;
- the bag of words counts each term in each text (or marks it with 1, with binary);
- TF-IDF multiplies the count tf by idf(t) = ln((1 + n) / (1 + df(t))) + 1, where n is the number of
  training texts and df(t) the number of them that hold t, and divides each row by its Euclidean norm.
  sublinear_tf replaces tf by 1 + ln(tf).
"""

from collections import Counter
from dataclasses import dataclass, field

import numpy as np
from scipy import sparse

from textclass.text import Analyzer


@dataclass
class BagOfWords:
    analyzer: Analyzer = field(default_factory=Analyzer)
    min_df: int = 1
    binary: bool = False
    vocabulary_: dict[str, int] = field(init=False, repr=False)

    def fit(self, texts: list[str]) -> "BagOfWords":
        if self.min_df < 1:
            raise ValueError(f"min_df must be 1 or more, not {self.min_df}")
        document_frequency: Counter[str] = Counter()
        for text in texts:
            document_frequency.update(set(self.analyzer(text)))
        kept = sorted(t for t, df in document_frequency.items() if df >= self.min_df)
        if not kept:
            raise ValueError("no term of the training texts reaches min_df")
        self.vocabulary_ = {term: j for j, term in enumerate(kept)}
        return self

    def transform(self, texts: list[str]) -> sparse.csr_matrix:
        indptr, indices, data = [0], [], []
        for text in texts:
            counts = Counter(
                self.vocabulary_[t]
                for t in self.analyzer(text)
                if t in self.vocabulary_
            )
            columns = sorted(counts)
            indices.extend(columns)
            data.extend(1 if self.binary else counts[j] for j in columns)
            indptr.append(len(indices))
        return sparse.csr_matrix(
            (
                np.asarray(data, dtype=float),
                np.asarray(indices, dtype=np.int64),
                indptr,
            ),
            shape=(len(texts), len(self.vocabulary_)),
        )

    def fit_transform(self, texts: list[str]) -> sparse.csr_matrix:
        return self.fit(texts).transform(texts)

    def feature_names(self) -> np.ndarray:
        names = np.empty(len(self.vocabulary_), dtype=object)
        for term, j in self.vocabulary_.items():
            names[j] = term
        return names


@dataclass
class Tfidf:
    """Counts of a BagOfWords weighted by idf and normalised; norm None leaves the rows as they are."""

    bag: BagOfWords = field(default_factory=BagOfWords)
    sublinear_tf: bool = False
    norm: str | None = "l2"
    idf_: np.ndarray = field(init=False, repr=False)

    @property
    def analyzer(self) -> Analyzer:
        return self.bag.analyzer

    def fit(self, texts: list[str]) -> "Tfidf":
        counts = self.bag.fit_transform(texts)
        n = counts.shape[0]
        df = np.bincount(counts.indices, minlength=counts.shape[1])
        self.idf_ = np.log((1.0 + n) / (1.0 + df)) + 1.0
        return self

    def transform(self, texts: list[str]) -> sparse.csr_matrix:
        X = self.bag.transform(texts).copy()
        if self.sublinear_tf:
            X.data = 1.0 + np.log(X.data)
        X = sparse.csr_matrix(X.multiply(self.idf_[np.newaxis, :]))
        if self.norm == "l2":
            lengths = np.sqrt(np.asarray(X.multiply(X).sum(axis=1)).ravel())
            lengths[lengths == 0] = 1.0
            X = sparse.csr_matrix(X.multiply(1.0 / lengths[:, np.newaxis]))
        elif self.norm is not None:
            raise ValueError(f"norm must be 'l2' or None, not {self.norm!r}")
        return X

    def fit_transform(self, texts: list[str]) -> sparse.csr_matrix:
        return self.fit(texts).transform(texts)

    def feature_names(self) -> np.ndarray:
        return self.bag.feature_names()


FEATURES = ("counts", "binary", "tfidf")


def make_features(
    kind: str,
    analyzer: Analyzer | None = None,
    min_df: int = 1,
    sublinear_tf: bool = False,
) -> BagOfWords | Tfidf:
    """counts and binary: a bag of words; tfidf: TF-IDF with l2 rows."""
    analyzer = analyzer or Analyzer()
    if kind == "counts":
        return BagOfWords(analyzer, min_df)
    if kind == "binary":
        return BagOfWords(analyzer, min_df, binary=True)
    if kind == "tfidf":
        return Tfidf(BagOfWords(analyzer, min_df), sublinear_tf=sublinear_tf)
    raise ValueError(f"the features must be one of {', '.join(FEATURES)}, not {kind!r}")
