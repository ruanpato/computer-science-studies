"""Principal component analysis, through the covariance matrix and through the singular value decomposition."""

from dataclasses import dataclass, field

import numpy as np

from clusters import siblings  # noqa: F401  (puts linear_algebra on the path)
from clusters.svd import svd

from linear_algebra import symmetric_eigenpairs  # isort: skip

METHODS = ("svd", "covariance")


def covariance(X: np.ndarray) -> np.ndarray:
    """The sample covariance matrix, with divisor n - 1."""
    centred = X - X.mean(axis=0)
    return centred.T @ centred / (len(X) - 1)


def oriented(components: np.ndarray) -> np.ndarray:
    """Each row with the sign that makes its entry of largest magnitude positive. A component and its opposite are
    the same axis, and the choice only makes two runs agree."""
    largest = components[
        np.arange(len(components)), np.argmax(np.abs(components), axis=1)
    ]
    return components * np.where(largest < 0, -1.0, 1.0)[:, np.newaxis]


@dataclass
class PCA:
    """The `n_components` orthogonal directions along which the data varies the most.

    - "svd": X - mean = U diag(s) V^T; the components are the rows of V^T and their variances s^2 / (n - 1);
    - "covariance": the eigenpairs of the covariance matrix, by the power method and deflation, one by one.

    `ratio_` is the share of the total variance that each component explains. The total comes from the variances
    of the features, so no component beyond the wanted ones is needed.
    """

    n_components: int = 2
    method: str = "svd"

    mean_: np.ndarray = field(init=False, repr=False)
    components_: np.ndarray = field(init=False, repr=False)
    variance_: np.ndarray = field(init=False, repr=False)
    ratio_: np.ndarray = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.method not in METHODS:
            raise ValueError(
                f"the method must be one of {', '.join(METHODS)}, not {self.method!r}"
            )

    def fit(self, X: np.ndarray, y=None) -> "PCA":
        X = np.asarray(X, dtype=float)
        n, d = X.shape
        if n < 2 or not 1 <= self.n_components <= min(n, d):
            raise ValueError(
                f"the number of components must be from 1 to {min(n, d)}, not {self.n_components}, with 2 "
                "samples or more"
            )
        self.mean_ = X.mean(axis=0)
        if self.method == "svd":
            _, s, vt = svd(X - self.mean_)
            self.components_ = oriented(vt[: self.n_components])
            self.variance_ = s[: self.n_components] ** 2 / (n - 1)
        else:
            pairs = symmetric_eigenpairs(covariance(X), self.n_components)
            self.components_ = oriented(np.array([pair.vector for pair in pairs]))
            self.variance_ = np.array([pair.value for pair in pairs])
        total = float(X.var(axis=0, ddof=1).sum())
        self.ratio_ = (
            self.variance_ / total if total > 0 else np.zeros_like(self.variance_)
        )
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        """The coordinates of the samples along the components."""
        return (np.asarray(X, dtype=float) - self.mean_) @ self.components_.T

    def inverse_transform(self, Z: np.ndarray) -> np.ndarray:
        """The points with those coordinates, back in the space of the features."""
        return self.mean_ + np.asarray(Z, dtype=float) @ self.components_
