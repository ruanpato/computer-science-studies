"""The numbers of the note on unsupervised learning."""

import math

import numpy as np
from clusters import PCA, KMeans
from clusters.kmeans import Run, lloyd
from clusters.mixture import equal_spheres, expectation
from clusters.selection import agreement, silhouette
from clusters.svd import svd
from sklearn.decomposition import NMF, LatentDirichletAllocation

from capybaras.data import COUNTS, NAP, SLICES, SUN, TABLE, WORDS


def groups() -> Run:
    """k-means on sun and slices, from the first two capybaras as centres."""
    return lloyd(TABLE, TABLE[:2].copy())


def soft_groups(variance: float = 4.0) -> np.ndarray:
    """The responsibilities of two round Gaussians of the same width on the centres of k-means."""
    return expectation(equal_spheres(groups().centres, variance), TABLE)[0]


def silhouettes() -> dict[int, float]:
    return {
        k: float(silhouette(TABLE, KMeans(k, seed=0).fit(TABLE).labels_))
        for k in (2, 3, 4)
    }


def components() -> PCA:
    return PCA(2).fit(TABLE)


def slopes() -> tuple[float, float, float]:
    """The slope of the first component, between the two regression lines: slices on sun, and sun on slices."""
    sun, slices = SUN - SUN.mean(), SLICES - SLICES.mean()
    first = components().components_[0]
    return (
        float(sun @ slices / (sun @ sun)),
        float(first[1] / first[0]),
        float(slices @ slices / (sun @ slices)),
    )


def letters_by_kmeans() -> tuple[np.ndarray, float]:
    """The groups of the letters, and the distortion of two centres."""
    model = KMeans(2, seed=0).fit(COUNTS)
    labels = model.labels_
    return (labels if labels[0] == 0 else 1 - labels), float(model.inertia_)


def latent_semantics() -> tuple[np.ndarray, np.ndarray]:
    """The singular values of the counts, and the two first directions over the words."""
    values = svd(COUNTS.astype(float))
    directions = values.vt[:2]
    return values.s, directions * np.sign(directions[:, [0]])


def nmf() -> tuple[np.ndarray, np.ndarray, float]:
    """X = Z W with no negative numbers, each row scaled to shares: the topics of each letter, the words of each
    topic, and the sum of squares that is left."""
    model = NMF(2, init="nndsvda", max_iter=5000, tol=1e-10)
    z = model.fit_transform(COUNTS.astype(float))
    size = model.components_.sum(axis=1)
    shares = z * size
    return (
        shares / shares.sum(axis=1, keepdims=True),
        model.components_ / size[:, None],
        float(model.reconstruction_err_**2),
    )


def lda(seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Latent Dirichlet allocation with two topics: the topics of each letter and the words of each topic, with the
    topic of the dogs first."""
    model = LatentDirichletAllocation(
        2,
        doc_topic_prior=0.5,
        topic_word_prior=0.5,
        max_iter=2000,
        evaluate_every=1,
        perp_tol=1e-9,
        mean_change_tol=1e-9,
        random_state=seed,
    )
    letters = model.fit_transform(COUNTS)
    words = model.components_ / model.components_.sum(axis=1, keepdims=True)
    order = [0, 1] if words[0, 0] > words[1, 0] else [1, 0]
    return letters[:, order], words[order]


# Every word of the letters with its topic, when only the bark of letter 4 is in doubt.
DOGS, TREES = {"tail", "walk"}, {"leaf", "root"}


def gibbs_weights(alpha: float = 0.5, beta: float = 0.5) -> np.ndarray:
    """The two probabilities, in the collapsed Gibbs sampler, for the topic of the bark in letter 4.

    The barks of letters 1 to 3 are with the dogs and the one of letter 5 with the trees, and each weight is
    (n_dk + alpha) (n_kw + beta) / (n_k + V beta), counted without the word in doubt.
    """
    n_dk, n_kw, n_k = np.zeros(2), np.zeros(2), np.zeros(2)
    for letter, counts in enumerate(COUNTS, start=1):
        for word, count in zip(WORDS, counts, strict=True):
            if word == "bark":
                if letter == 4:
                    continue
                topic = 0 if letter <= 3 else 1
                n_kw[topic] += count
            else:
                topic = 0 if word in DOGS else 1
            n_k[topic] += count
            if letter == 4:
                n_dk[topic] += count
    weights = (n_dk + alpha) * (n_kw + beta) / (n_k + len(WORDS) * beta)
    return weights / weights.sum()


def coherence(words: tuple[str, ...]) -> float:
    """The UMass coherence: the sum, over the pairs, of ln((D(w_i, w_j) + 1) / D(w_j)), with w_j before w_i."""
    present = {word: COUNTS[:, k] > 0 for k, word in enumerate(WORDS)}
    total = 0.0
    for i in range(1, len(words)):
        for j in range(i):
            both = int(np.sum(present[words[i]] & present[words[j]]))
            total += math.log((both + 1) / int(np.sum(present[words[j]])))
    return total


def naps_and_groups() -> tuple[np.ndarray, float]:
    """The groups of k-means beside the naps, which they never saw: the table and the adjusted Rand index."""
    found = agreement(NAP, np.repeat([0, 1], 3))
    return found.table, found.rand
