"""Checks and conversions shared by the routines: every routine works on float64 copies of its input."""

import numpy as np

from linear_algebra.errors import ShapeError

EPS = float(np.finfo(np.float64).eps)


def as_matrix(a: object, name: str = "A") -> np.ndarray:
    """A float64 copy of a two-dimensional array, with finite entries."""
    matrix = np.array(a, dtype=np.float64)
    if matrix.ndim != 2 or matrix.size == 0:
        raise ShapeError(
            f"{name} must be a non-empty matrix (a 2-D array), not shape {matrix.shape}."
        )
    if not np.all(np.isfinite(matrix)):
        raise ShapeError(f"{name} has an entry that is infinite or not a number.")
    return matrix


def as_square(a: object, name: str = "A") -> np.ndarray:
    matrix = as_matrix(a, name)
    if matrix.shape[0] != matrix.shape[1]:
        raise ShapeError(
            f"{name} must be square, not {matrix.shape[0]} x {matrix.shape[1]}."
        )
    return matrix


def as_right_side(b: object, rows: int, name: str = "b") -> np.ndarray:
    """A float64 copy of a vector of `rows` entries, or of a matrix with `rows` rows (several right sides)."""
    side = np.array(b, dtype=np.float64)
    if side.ndim not in (1, 2) or side.shape[0] != rows:
        raise ShapeError(
            f"{name} must have {rows} rows to match the matrix, not shape {side.shape}."
        )
    if not np.all(np.isfinite(side)):
        raise ShapeError(f"{name} has an entry that is infinite or not a number.")
    return side


def norm2(v: np.ndarray) -> float:
    """The Euclidean norm, from the dot product."""
    return float(np.sqrt(v @ v))


def is_symmetric(a: np.ndarray) -> bool:
    scale = max(float(np.max(np.abs(a))), 1.0)
    return bool(np.all(np.abs(a - a.T) <= 100 * EPS * scale))
