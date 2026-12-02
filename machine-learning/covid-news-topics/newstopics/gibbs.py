"""Latent Dirichlet allocation by collapsed Gibbs sampling (Griffiths and Steyvers, 2004).

Every token has a topic. One sweep visits each token, takes it out of the counts and draws its topic again:

    P(topic k | the other topics)  proportional to  (n_dk + alpha) (n_kw + beta) / (n_k + V beta)

with n_dk the tokens of the document in topic k, n_kw the occurrences of the word in topic k, n_k the tokens
of topic k and V the size of the dictionary. After the burn-in, the counts of some sweeps are averaged.

The counts are integers and the random numbers come from one NumPy generator, so a seed gives the same topics
whatever the number of threads. numba compiles the inner loop.
"""

from collections.abc import Callable
from dataclasses import dataclass, field

import numba
import numpy as np
from scipy import sparse
from scipy.special import gammaln

ALPHA_SUM = 5.0
BETA = 0.01
SWEEPS = 600
BURN_IN = 400
LAG = 20


@dataclass(frozen=True)
class Settings:
    """What a run is, apart from its data. alpha_sum is shared by the topics: alpha = alpha_sum / K."""

    topics: int
    seed: int
    alpha_sum: float = ALPHA_SUM
    beta: float = BETA
    sweeps: int = SWEEPS
    burn_in: int = BURN_IN
    lag: int = LAG

    def __post_init__(self) -> None:
        if self.topics < 2:
            raise ValueError("a model needs at least 2 topics")
        if not 0 <= self.burn_in < self.sweeps or self.lag < 1:
            raise ValueError("the burn-in has to be shorter than the number of sweeps")
        if self.sweeps - self.burn_in < self.lag:
            raise ValueError("no sweep is sampled: lower the lag or the burn-in")
        if self.alpha_sum <= 0 or self.beta <= 0:
            raise ValueError("alpha and beta have to be positive")

    @property
    def alpha(self) -> float:
        return self.alpha_sum / self.topics


@dataclass(frozen=True)
class Result:
    """topic_word is K x V and document_topic D x K; every row is a distribution."""

    topic_word: np.ndarray
    document_topic: np.ndarray
    topic_tokens: np.ndarray
    log_joint: list[tuple[int, float]] = field(default_factory=list)


@numba.njit(cache=True)
def sweep(
    documents: np.ndarray,
    words: np.ndarray,
    topics: np.ndarray,
    document_topic: np.ndarray,
    word_topic: np.ndarray,
    topic_tokens: np.ndarray,
    alpha: float,
    beta: float,
    uniforms: np.ndarray,
) -> None:
    """One sweep over every token, in place; uniforms has one number in [0, 1) per token."""
    n_topics = topic_tokens.shape[0]
    beta_sum = beta * word_topic.shape[0]
    weights = np.empty(n_topics)
    inverse = np.empty(n_topics)
    for k in range(n_topics):
        inverse[k] = 1.0 / (topic_tokens[k] + beta_sum)
    for i in range(topics.shape[0]):
        d, w, old = documents[i], words[i], topics[i]
        document_topic[d, old] -= 1
        word_topic[w, old] -= 1
        topic_tokens[old] -= 1
        inverse[old] = 1.0 / (topic_tokens[old] + beta_sum)
        for k in range(n_topics):
            weights[k] = (
                (document_topic[d, k] + alpha) * (word_topic[w, k] + beta) * inverse[k]
            )
        total = 0.0
        for k in range(n_topics):
            total += weights[k]
        target = uniforms[i] * total
        new = 0
        reached = weights[0]
        while reached <= target and new < n_topics - 1:
            new += 1
            reached += weights[new]
        topics[i] = new
        document_topic[d, new] += 1
        word_topic[w, new] += 1
        topic_tokens[new] += 1
        inverse[new] = 1.0 / (topic_tokens[new] + beta_sum)


def log_joint(
    document_topic: np.ndarray,
    word_topic: np.ndarray,
    topic_tokens: np.ndarray,
    alpha: float,
    beta: float,
) -> float:
    """log P(words, topics of the tokens), with both families of distributions integrated out.

    It is what the sampler climbs: it rises while the chain leaves its random start and then only wavers.
    """
    size, n_topics = word_topic.shape
    n_documents = document_topic.shape[0]
    words = n_topics * (gammaln(size * beta) - size * gammaln(beta))
    words += gammaln(word_topic + beta).sum()
    words -= gammaln(topic_tokens + size * beta).sum()
    topics = n_documents * (gammaln(n_topics * alpha) - n_topics * gammaln(alpha))
    topics += gammaln(document_topic + alpha).sum()
    topics -= gammaln(document_topic.sum(axis=1) + n_topics * alpha).sum()
    return float(words + topics)


def tokens_of(matrix: sparse.csr_array) -> tuple[np.ndarray, np.ndarray]:
    """The document and the word of every token of a count matrix, document by document."""
    coo = matrix.tocoo()
    rows, columns = coo.coords
    return (
        np.repeat(rows, coo.data).astype(np.int32),
        np.repeat(columns, coo.data).astype(np.int32),
    )


def fit(
    matrix: sparse.csr_array,
    settings: Settings,
    progress: Callable[[int, float], None] | None = None,
) -> Result:
    """Sample the topics of a document-word matrix."""
    matrix = sparse.csr_array(matrix)
    matrix.sort_indices()
    documents, words = tokens_of(matrix)
    n_documents, size = matrix.shape
    if len(words) == 0:
        raise ValueError("the document-word matrix is empty")
    rng = np.random.default_rng(settings.seed)
    n_topics, alpha, beta = settings.topics, settings.alpha, settings.beta
    topics = rng.integers(n_topics, size=len(words), dtype=np.int32)
    document_topic = np.zeros((n_documents, n_topics), dtype=np.int32)
    word_topic = np.zeros((size, n_topics), dtype=np.int32)
    np.add.at(document_topic, (documents, topics), 1)
    np.add.at(word_topic, (words, topics), 1)
    topic_tokens = word_topic.sum(axis=0).astype(np.int32)

    sum_document_topic = np.zeros((n_documents, n_topics), dtype=np.int64)
    sum_word_topic = np.zeros((size, n_topics), dtype=np.int64)
    samples = 0
    trace = []
    for s in range(1, settings.sweeps + 1):
        sweep(
            documents,
            words,
            topics,
            document_topic,
            word_topic,
            topic_tokens,
            alpha,
            beta,
            rng.random(len(words)),
        )
        if s > settings.burn_in and (s - settings.burn_in) % settings.lag == 0:
            sum_document_topic += document_topic
            sum_word_topic += word_topic
            samples += 1
        if s == 1 or s % settings.lag == 0:
            joint = log_joint(document_topic, word_topic, topic_tokens, alpha, beta)
            trace.append((s, joint))
            if progress:
                progress(*trace[-1])

    mean_words = sum_word_topic.T / samples
    mean_documents = sum_document_topic / samples
    topic_word = (mean_words + beta) / (
        mean_words.sum(axis=1, keepdims=True) + size * beta
    )
    theta = (mean_documents + alpha) / (
        mean_documents.sum(axis=1, keepdims=True) + n_topics * alpha
    )
    return Result(topic_word, theta, mean_words.sum(axis=1), trace)
