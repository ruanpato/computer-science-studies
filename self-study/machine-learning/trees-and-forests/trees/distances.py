"""Distances between every point of one set and every point of another."""

import numpy as np

METRICS = ("euclidean", "manhattan", "chebyshev", "minkowski")


def pairwise(
    A: np.ndarray, B: np.ndarray, metric: str = "euclidean", p: float = 3.0
) -> np.ndarray:
    """D[i, j] = the distance from A[i] to B[j].

    - euclidean: sqrt(sum (a - b)^2), the straight line;
    - manhattan: sum |a - b|, along the streets of a chessboard city;
    - chebyshev: max |a - b|, the moves of a chess king;
    - minkowski: (sum |a - b|^p)^(1/p) with p >= 1, which is manhattan at p = 1, euclidean at p = 2 and tends
      to chebyshev as p grows.
    """
    A, B = np.atleast_2d(np.asarray(A, float)), np.atleast_2d(np.asarray(B, float))
    if A.shape[1] != B.shape[1]:
        raise ValueError(f"the points have {A.shape[1]} and {B.shape[1]} features")
    gaps = np.abs(A[:, np.newaxis, :] - B[np.newaxis, :, :])
    if metric == "euclidean":
        return np.sqrt(np.einsum("ijk,ijk->ij", gaps, gaps))
    if metric == "manhattan":
        return gaps.sum(axis=2)
    if metric == "chebyshev":
        return gaps.max(axis=2)
    if metric == "minkowski":
        if p < 1:
            raise ValueError(
                f"with p = {p:g}, below 1, the triangle inequality does not hold"
            )
        return np.power(gaps, p).sum(axis=2) ** (1.0 / p)
    raise ValueError(f"the metric must be one of {', '.join(METRICS)}, not {metric!r}")
