"""Two other ways to the same kind of model, from scikit-learn, and the match between the topics of two models.

- nmf: non-negative matrix factorisation of the TF-IDF matrix, X ~ W H, with the rows of W and H divided by
  their sums so that they read as shares;
- variational_lda: the same model as gibbs, fitted by variational Bayes instead of sampling.

BLAS is held to one thread, because its sums can differ in the last digits with another number of threads.
"""

from dataclasses import dataclass

import numpy as np
from scipy import sparse
from scipy.optimize import linear_sum_assignment
from sklearn.decomposition import NMF, LatentDirichletAllocation
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits

from newstopics.model import dominant


def _shares(weights: np.ndarray) -> np.ndarray:
    total = weights.sum(axis=1, keepdims=True)
    uniform = np.full_like(weights, 1 / weights.shape[1])
    return np.divide(weights, total, out=uniform, where=total > 0)


def nmf(
    matrix: sparse.csr_array, topics: int, seed: int
) -> tuple[np.ndarray, np.ndarray]:
    """Topic-word and document-topic shares by NMF of the TF-IDF matrix."""
    with threadpool_limits(1):
        weights = TfidfTransformer().fit_transform(sparse.csr_matrix(matrix))
        model = NMF(topics, init="nndsvda", random_state=seed, max_iter=1000)
        documents = model.fit_transform(weights)
    return _shares(model.components_), _shares(documents)


def variational_lda(
    matrix: sparse.csr_array,
    topics: int,
    seed: int,
    alpha: float,
    beta: float,
    iterations: int = 50,
) -> tuple[np.ndarray, np.ndarray]:
    """Topic-word and document-topic shares by the batch variational LDA of scikit-learn."""
    if alpha > 1:
        raise ValueError(
            f"scikit-learn takes an alpha of at most 1, not {alpha:g}; fit more topics or lower alpha_sum"
        )
    with threadpool_limits(1):
        model = LatentDirichletAllocation(
            topics,
            doc_topic_prior=alpha,
            topic_word_prior=beta,
            learning_method="batch",
            max_iter=iterations,
            random_state=seed,
            n_jobs=1,
        )
        documents = model.fit_transform(sparse.csr_matrix(matrix))
    return _shares(model.components_), _shares(documents)


@dataclass(frozen=True)
class Match:
    """pair[k] is the topic of the second model matched with topic k of the first."""

    pair: np.ndarray
    affinity: np.ndarray
    shared_words: np.ndarray
    same_documents: float
    adjusted_rand: float


def match(
    first: tuple[np.ndarray, np.ndarray],
    second: tuple[np.ndarray, np.ndarray],
    top: int = 10,
) -> Match:
    """Pair the topics of two models with as many, so that their word distributions are the closest.

    The affinity of two distributions is the sum of sqrt(p q): 1 when they are equal, 0 when no word is in
    both. same_documents is the share of documents whose dominant topics are a matched pair.
    """
    words_a, documents_a = first
    words_b, documents_b = second
    affinity = np.sqrt(words_a) @ np.sqrt(words_b).T
    rows, pair = linear_sum_assignment(-affinity)
    tops_a = np.argsort(-words_a, axis=1, kind="stable")[:, :top]
    tops_b = np.argsort(-words_b, axis=1, kind="stable")[:, :top]
    shared = [
        len(set(tops_a[a].tolist()) & set(tops_b[b].tolist()))
        for a, b in zip(rows, pair, strict=True)
    ]
    chosen_a, chosen_b = dominant(documents_a), dominant(documents_b)
    return Match(
        pair,
        affinity[rows, pair],
        np.array(shared),
        float(np.mean(pair[chosen_a] == chosen_b)),
        float(adjusted_rand_score(chosen_a, chosen_b)),
    )
