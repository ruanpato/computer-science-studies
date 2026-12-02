"""Mixtures of Gaussians learned by expectation-maximisation."""

from dataclasses import dataclass, field
from math import log, pi

import numpy as np

from clusters import siblings  # noqa: F401  (puts linear_algebra on the path)
from clusters.kmeans import assign, lloyd, plus_plus

from linear_algebra import (  # isort: skip
    NotPositiveDefiniteError,
    cholesky,
    forward_substitution,
)

SHAPES = ("full", "diagonal", "spherical")


@dataclass(frozen=True)
class Mixture:
    """p(x) = sum_k weights[k] N(x; means[k], covariances[k]), with one d x d covariance per component whatever its
    shape."""

    weights: np.ndarray
    means: np.ndarray
    covariances: np.ndarray

    @property
    def k(self) -> int:
        return len(self.weights)

    def log_joint(self, X: np.ndarray) -> np.ndarray:
        """ln(weights[k] N(x; means[k], covariances[k])) for each sample and each component."""
        with np.errstate(divide="ignore"):
            log_weights = np.log(self.weights)
        densities = [
            log_gaussian(X, mean, covariance)
            for mean, covariance in zip(self.means, self.covariances, strict=True)
        ]
        return log_weights + np.column_stack(densities)

    def log_density(self, X: np.ndarray) -> np.ndarray:
        """ln p(x) of each sample."""
        return log_sum_exp(self.log_joint(np.asarray(X, dtype=float)))

    def sample(self, n: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
        """n samples and the component of each: the component by the weights, then m + L z with L L^T = S."""
        z = rng.choice(self.k, size=n, p=self.weights)
        X = rng.standard_normal((n, self.means.shape[1]))
        for k in range(self.k):
            X[z == k] = X[z == k] @ cholesky(self.covariances[k]).T + self.means[k]
        return X, z


def log_gaussian(X: np.ndarray, mean: np.ndarray, covariance: np.ndarray) -> np.ndarray:
    """ln N(x; m, S) = -(d ln 2 pi + ln det S + (x - m)^T S^-1 (x - m)) / 2.

    With S = L L^T, ln det S is twice the sum of ln L_jj, and the quadratic form is ||y||^2 for L y = x - m, so
    neither the inverse nor the determinant is computed.
    """
    lower = cholesky(covariance)
    y = forward_substitution(lower, (X - mean).T)
    half_log_det = float(np.log(np.diag(lower)).sum())
    return -0.5 * (X.shape[1] * log(2 * pi) + np.sum(y * y, axis=0)) - half_log_det


def log_sum_exp(values: np.ndarray) -> np.ndarray:
    """ln(sum exp(v)) over the last axis. The largest value is taken out first: the sum of exp(-1000) and exp(-1001)
    would be 0 in floating point, and exp(0) + exp(-1) is not."""
    largest = values.max(axis=-1, keepdims=True)
    return largest[..., 0] + np.log(np.exp(values - largest).sum(axis=-1))


def expectation(mixture: Mixture, X: np.ndarray) -> tuple[np.ndarray, float]:
    """The E step: the responsibilities r[i, k], the posterior probability that the sample i came from the component
    k, and the log-likelihood of the data, ln p(X)."""
    joint = mixture.log_joint(X)
    densities = log_sum_exp(joint)
    return np.exp(joint - densities[:, np.newaxis]), float(densities.sum())


def maximisation(
    X: np.ndarray, responsibilities: np.ndarray, shape: str = "full", ridge: float = 0.0
) -> Mixture:
    """The M step: the shares, the means and the covariances of the samples, each one weighted by its
    responsibilities. `ridge` is added to the diagonal of each covariance.

    "diagonal" keeps the variances alone, and "spherical" their mean.
    """
    n, d = X.shape
    counts = responsibilities.sum(axis=0)
    if np.any(counts <= 0):
        raise ValueError("a component lost all its samples")
    means = (responsibilities.T @ X) / counts[:, np.newaxis]
    covariances = np.empty((len(counts), d, d))
    for k, count in enumerate(counts):
        gaps = X - means[k]
        if shape == "full":
            covariance = (responsibilities[:, k, np.newaxis] * gaps).T @ gaps / count
            covariance = (covariance + covariance.T) / 2
        else:
            variances = responsibilities[:, k] @ (gaps * gaps) / count
            if shape == "spherical":
                variances = np.full(d, variances.mean())
            covariance = np.diag(variances)
        covariances[k] = covariance + ridge * np.eye(d)
    return Mixture(counts / n, means, covariances)


@dataclass(frozen=True)
class Fit:
    """`history[i]` is ln p(X) of the mixture `path[i]`: the starting one, and the one after each iteration."""

    mixture: Mixture
    history: list[float]
    path: list[Mixture]
    converged: bool

    @property
    def log_likelihood(self) -> float:
        return self.history[-1]


def em(
    X: np.ndarray,
    start: Mixture,
    shape: str = "full",
    ridge: float = 0.0,
    max_iterations: int = 500,
    tolerance: float = 1e-8,
) -> Fit:
    """Repeat the E and the M steps until ln p(X) grows less than `tolerance` per sample.

    Without the ridge no iteration can lower the likelihood. With it, the M step is not exactly the maximum, and
    near the end the likelihood may fall by about as little as the ridge.
    """
    X = np.asarray(X, dtype=float)
    mixture, history, path = start, [], []
    for iteration in range(max_iterations + 1):
        try:
            responsibilities, log_likelihood = expectation(mixture, X)
        except NotPositiveDefiniteError as error:
            raise ValueError(
                "a component collapsed on a few samples and its covariance is no longer positive definite. "
                "Try a larger ridge, fewer components or a simpler shape."
            ) from error
        history.append(log_likelihood)
        path.append(mixture)
        if iteration and history[-1] - history[-2] < tolerance * len(X):
            return Fit(mixture, history, path, True)
        if iteration < max_iterations:
            mixture = maximisation(X, responsibilities, shape, ridge)
    return Fit(mixture, history, path, False)


def parameter_count(k: int, d: int, shape: str) -> int:
    """The free numbers of a mixture: k - 1 weights, k means and the covariances."""
    covariance = {"full": d * (d + 1) // 2, "diagonal": d, "spherical": 1}[shape]
    return k - 1 + k * d + k * covariance


def bic(log_likelihood: float, n: int, k: int, d: int, shape: str) -> float:
    """The Bayesian information criterion, -2 ln p(X) + (free numbers) ln n: the lower the better."""
    return -2 * log_likelihood + parameter_count(k, d, shape) * log(n)


@dataclass
class GaussianMixture:
    """The most likely of `restarts` fits. Each one starts from the groups of one k-means descent.

    The default ridge, a millionth of the mean variance of the features, stops a component from shrinking onto a
    single sample, where the likelihood has no limit.
    """

    k: int = 3
    shape: str = "full"
    restarts: int = 5
    ridge: float | None = None
    max_iterations: int = 500
    tolerance: float = 1e-8
    seed: int = 0

    best_: Fit = field(init=False, repr=False)
    fits_: list[Fit] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.k < 1 or self.restarts < 1:
            raise ValueError(
                f"k and restarts must be at least 1, not {self.k} and {self.restarts}"
            )
        if self.shape not in SHAPES:
            raise ValueError(
                f"the shape must be one of {', '.join(SHAPES)}, not {self.shape!r}"
            )

    def fit(self, X: np.ndarray, y=None) -> "GaussianMixture":
        X = np.asarray(X, dtype=float)
        if len(X) < max(2, self.k):
            raise ValueError(
                f"{self.k} components cannot be learned from {len(X)} samples"
            )
        self.n_, self.d_ = X.shape
        ridge = 1e-6 * float(X.var(axis=0).mean()) if self.ridge is None else self.ridge
        rng = np.random.default_rng(self.seed)
        self.fits_ = []
        for _ in range(self.restarts):
            labels = lloyd(X, plus_plus(X, self.k, rng)).labels
            start = maximisation(X, np.eye(self.k)[labels], self.shape, ridge)
            self.fits_.append(
                em(X, start, self.shape, ridge, self.max_iterations, self.tolerance)
            )
        self.best_ = max(self.fits_, key=lambda fit: fit.log_likelihood)
        return self

    @property
    def mixture_(self) -> Mixture:
        return self.best_.mixture

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return expectation(self.mixture_, np.asarray(X, dtype=float))[0]

    def predict(self, X: np.ndarray) -> np.ndarray:
        return np.argmax(self.predict_proba(X), axis=1)

    @property
    def bic_(self) -> float:
        """The BIC of the training data."""
        return bic(self.best_.log_likelihood, self.n_, self.k, self.d_, self.shape)


def equal_spheres(centres: np.ndarray, variance: float) -> Mixture:
    """A mixture with equal weights and the covariance variance * I everywhere. As the variance goes to 0, its
    responsibilities go to 0 and 1, and an EM step of its means becomes a step of k-means."""
    k, d = centres.shape
    return Mixture(np.full(k, 1 / k), centres, np.tile(variance * np.eye(d), (k, 1, 1)))


def hard(X: np.ndarray, centres: np.ndarray) -> np.ndarray:
    """The assignment of k-means as responsibilities of 0 and 1."""
    return np.eye(len(centres))[assign(X, centres)[0]]
