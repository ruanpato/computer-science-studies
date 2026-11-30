"""Cholesky factorisation A = L L^T of a symmetric positive definite matrix, and the solve that uses it."""

import numpy as np

from linear_algebra.arrays import as_right_side, as_square, is_symmetric
from linear_algebra.elimination import back_substitution, forward_substitution
from linear_algebra.errors import NotPositiveDefiniteError, ShapeError


def cholesky(a: object) -> np.ndarray:
    """The lower triangular L with positive diagonal and A = L L^T.

    Column by column: l_jj = sqrt(a_jj - sum_{k<j} l_jk^2) and l_ij = (a_ij - sum_{k<j} l_ik l_jk) / l_jj
    for i > j. A pivot that is zero or negative means A is not positive definite, at least not in
    floating point.
    """
    matrix = as_square(a)
    if not is_symmetric(matrix):
        raise ShapeError("Cholesky needs a symmetric matrix; this one is not.")
    n = matrix.shape[0]
    lower = np.zeros_like(matrix)
    for j in range(n):
        pivot = matrix[j, j] - lower[j, :j] @ lower[j, :j]
        if pivot <= 0:
            raise NotPositiveDefiniteError(
                f"pivot {j + 1} of Cholesky is {pivot:.3g}, not positive: the matrix is not positive "
                "definite in floating point. For least squares, use the QR method instead."
            )
        lower[j, j] = np.sqrt(pivot)
        lower[j + 1 :, j] = (
            matrix[j + 1 :, j] - lower[j + 1 :, :j] @ lower[j, :j]
        ) / lower[j, j]
    return lower


def cholesky_solve(lower: np.ndarray, b: object) -> np.ndarray:
    """Solve A x = b from A = L L^T: L y = b, then L^T x = y."""
    side = as_right_side(b, lower.shape[0])
    return back_substitution(lower.T, forward_substitution(lower, side))
