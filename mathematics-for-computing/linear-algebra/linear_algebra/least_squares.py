"""Least squares, min ||A x - b||_2, by the normal equations and by QR, and polynomial fits built on them."""

import numpy as np

from linear_algebra.arrays import EPS, as_matrix, as_right_side
from linear_algebra.cholesky import cholesky, cholesky_solve
from linear_algebra.elimination import back_substitution
from linear_algebra.errors import RankDeficientError, ShapeError
from linear_algebra.qr import qr_decompose


def _checked(a: object, b: object) -> tuple[np.ndarray, np.ndarray]:
    matrix = as_matrix(a)
    m, n = matrix.shape
    if m < n:
        raise ShapeError(
            f"least squares here needs at least as many rows (equations) as columns (unknowns), "
            f"not {m} x {n}."
        )
    return matrix, as_right_side(b, m)


def lstsq_normal(a: object, b: object) -> np.ndarray:
    """Solve the normal equations A^T A x = A^T b with Cholesky.

    Fast and short, but the condition number of A^T A is the square of that of A, so half the digits can
    be lost; a pivot that rounds to zero or below raises NotPositiveDefiniteError.
    """
    matrix, side = _checked(a, b)
    return cholesky_solve(cholesky(matrix.T @ matrix), matrix.T @ side)


def lstsq_qr(a: object, b: object) -> np.ndarray:
    """Solve min ||A x - b|| from A = Q R: R x = Q^T b, without forming A^T A.

    Q keeps lengths, so ||A x - b||^2 = ||R x - Q^T b||^2 + ||(I - Q Q^T) b||^2 and only the first term
    depends on x. A diagonal entry of R below max(m, n) * eps * max |r_jj| means dependent columns.
    """
    matrix, side = _checked(a, b)
    factors = qr_decompose(matrix)
    diagonal = np.abs(np.diag(factors.r))
    tolerance = max(matrix.shape) * EPS * float(np.max(diagonal))
    small = np.flatnonzero(diagonal <= tolerance)
    if small.size:
        raise RankDeficientError(
            f"column {small[0] + 1} of A depends on the columns before it (up to rounding), so the "
            "least-squares solution is not unique; remove that column."
        )
    return back_substitution(factors.r, factors.q.T @ side)


def vandermonde(t: object, degree: int) -> np.ndarray:
    """The matrix with columns 1, t, t^2, ..., t^degree."""
    points = np.array(t, dtype=np.float64).reshape(-1)
    if degree < 0:
        raise ShapeError(f"the degree must be 0 or more, not {degree}.")
    return points[:, None] ** np.arange(degree + 1)


def fit_polynomial(t: object, y: object, degree: int, method: str = "qr") -> np.ndarray:
    """Coefficients c_0, ..., c_degree, lowest first, of the polynomial that fits the points in least squares."""
    solvers = {"qr": lstsq_qr, "normal": lstsq_normal}
    if method not in solvers:
        raise ShapeError(f'method must be "qr" or "normal", not "{method}".')
    return solvers[method](vandermonde(t, degree), y)


def evaluate_polynomial(coefficients: np.ndarray, t: object) -> np.ndarray:
    """Horner's rule, from the highest coefficient down."""
    points = np.array(t, dtype=np.float64)
    value = np.zeros_like(points)
    for c in coefficients[::-1]:
        value = value * points + c
    return value
