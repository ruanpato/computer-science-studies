"""The same algorithms of scikit-learn, from the same starting points, on the same data."""

import warnings
from dataclasses import dataclass

import numpy as np

from clusters.data import load
from clusters.kmeans import lloyd, plus_plus
from clusters.mixture import SHAPES, GaussianMixture, bic, em, maximisation
from clusters.pca import PCA
from clusters.selection import agreement, silhouette


@dataclass(frozen=True)
class Row:
    """What was compared and where, and the largest difference, relative to the size of the numbers."""

    what: str
    reference: str
    dataset: str
    gap: float


def gap(ours, theirs) -> float:
    ours, theirs = np.asarray(ours, dtype=float), np.asarray(theirs, dtype=float)
    if ours.shape != theirs.shape:
        raise ValueError(f"the shapes {ours.shape} and {theirs.shape} differ")
    return float(np.max(np.abs(ours - theirs)) / max(1.0, np.max(np.abs(theirs))))


def up_to_sign(ours: np.ndarray, theirs: np.ndarray) -> float:
    """The largest difference between the rows, each one with the sign that brings it closer."""
    signs = np.where(np.sum(ours * theirs, axis=1) < 0, -1.0, 1.0)
    return gap(ours * signs[:, np.newaxis], theirs)


def sklearn_em(X: np.ndarray, start, shape: str, ridge: float, iterations: int):
    """GaussianMixture with the given start, stopped after exactly this many iterations."""
    from sklearn import mixture

    names = {"full": "full", "diagonal": "diag", "spherical": "spherical"}
    precisions = np.linalg.inv(start.covariances)
    if shape == "diagonal":
        precisions = np.diagonal(precisions, axis1=1, axis2=2)
    elif shape == "spherical":
        precisions = precisions[:, 0, 0]
    model = mixture.GaussianMixture(
        start.k,
        covariance_type=names[shape],
        tol=0.0,
        reg_covar=ridge,
        max_iter=iterations,
        weights_init=start.weights,
        means_init=start.means,
        precisions_init=precisions,
        random_state=0,
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # it warns that it did not converge
        return model.fit(X)


def compare_kmeans(name: str, k: int, seed: int = 0) -> list[Row]:
    from sklearn.cluster import KMeans

    X = load(name).X
    centres = plus_plus(X, k, np.random.default_rng(seed))
    ours = lloyd(X, centres)
    theirs = KMeans(k, init=centres, n_init=1, tol=0.0, algorithm="lloyd").fit(X)
    return [
        Row(
            "k-means: inertia from the same centres",
            "KMeans",
            name,
            gap(ours.inertia, theirs.inertia_),
        ),
        Row(
            "k-means: the group of each sample",
            "KMeans",
            name,
            float(np.mean(ours.labels != theirs.labels_)),
        ),
    ]


def compare_pca(name: str, q: int) -> list[Row]:
    from sklearn.decomposition import PCA as Reference

    X = load(name).X
    theirs = Reference(q, svd_solver="full").fit(X)
    rows = []
    for method in ("svd", "covariance"):
        ours = PCA(q, method).fit(X)
        rows += [
            Row(
                f"PCA by {method}: {q} components, up to sign",
                "PCA",
                name,
                up_to_sign(ours.components_, theirs.components_),
            ),
            Row(
                f"PCA by {method}: explained variance and ratio",
                "PCA",
                name,
                max(
                    gap(ours.variance_, theirs.explained_variance_),
                    gap(ours.ratio_, theirs.explained_variance_ratio_),
                ),
            ),
        ]
    return rows


def compare_em(
    name: str, k: int, shape: str, iterations: int = 15, seed: int = 0
) -> list[Row]:
    X = load(name).X
    ridge = 1e-6
    labels = lloyd(X, plus_plus(X, k, np.random.default_rng(seed))).labels
    start = maximisation(X, np.eye(k)[labels], shape, ridge)
    ours = em(X, start, shape, ridge, iterations, tolerance=-np.inf)
    theirs = sklearn_em(X, start, shape, ridge, iterations)
    covariances = theirs.covariances_
    if shape == "diagonal":
        covariances = np.array([np.diag(v) for v in covariances])
    elif shape == "spherical":
        covariances = np.array([v * np.eye(X.shape[1]) for v in covariances])
    found = ours.mixture
    return [
        Row(
            f"EM, {shape}: ln p(X) after {iterations} iterations",
            "GaussianMixture",
            name,
            gap(ours.log_likelihood, theirs.score(X) * len(X)),
        ),
        Row(
            f"EM, {shape}: weights, means and covariances",
            "GaussianMixture",
            name,
            max(
                gap(found.weights, theirs.weights_),
                gap(found.means, theirs.means_),
                gap(found.covariances, covariances),
            ),
        ),
    ]


def compare_scores(name: str, k: int) -> list[Row]:
    from sklearn import metrics

    data = load(name)
    model = GaussianMixture(k, restarts=1).fit(data.X)
    labels = model.predict(data.X)
    ours = em(data.X, model.mixture_, "full", 1e-6, 1, tolerance=-np.inf)
    theirs = sklearn_em(data.X, model.mixture_, "full", 1e-6, 1)
    return [
        Row(
            "mean silhouette",
            "silhouette_score",
            name,
            gap(
                silhouette(data.X, labels),
                metrics.silhouette_score(data.X, labels),
            ),
        ),
        Row(
            "adjusted Rand index",
            "adjusted_rand_score",
            name,
            gap(
                agreement(data.y, labels).rand,
                metrics.adjusted_rand_score(data.y, labels),
            ),
        ),
        Row(
            "BIC",
            "GaussianMixture.bic",
            name,
            gap(
                bic(ours.log_likelihood, len(data.X), k, data.X.shape[1], "full"),
                theirs.bic(data.X),
            ),
        ),
    ]


def compare() -> list[Row]:
    rows = []
    for name, k in (("bees", 5), ("socks", 3), ("digits", 10)):
        rows += compare_kmeans(name, k)
    rows += compare_pca("socks", 2) + compare_pca("digits", 10)
    for shape in SHAPES:
        rows += compare_em("socks", 3, shape)
    return rows + compare_scores("socks", 3)
