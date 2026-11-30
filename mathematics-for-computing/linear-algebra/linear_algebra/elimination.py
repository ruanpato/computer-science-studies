"""Gaussian elimination on the augmented matrix [A | b], with partial pivoting, and the two substitutions."""

from dataclasses import dataclass

import numpy as np

from linear_algebra.arrays import as_right_side, as_square
from linear_algebra.errors import ShapeError, SingularMatrixError


@dataclass(frozen=True)
class Step:
    """One stage of the elimination, for the step-by-step printout.

    `kind` is "swap" for a row exchange and "eliminate" for the zeros made below one pivot; `operations`
    lists the row operations in words, and `augmented` is the augmented matrix after the stage.
    """

    kind: str
    column: int
    operations: tuple[str, ...]
    augmented: np.ndarray


def forward_substitution(
    lower: np.ndarray, b: np.ndarray, unit_diagonal: bool = False
) -> np.ndarray:
    """Solve L y = b for a lower triangular L, from the first row down.

    With `unit_diagonal`, the diagonal of L is taken as ones and not read, as in the L of an LU factorisation.
    """
    n = lower.shape[0]
    y = np.array(b, dtype=np.float64)
    for i in range(n):
        y[i] -= lower[i, :i] @ y[:i]
        if not unit_diagonal:
            if lower[i, i] == 0:
                raise SingularMatrixError(
                    f"the diagonal entry {i + 1} of the triangular matrix is zero."
                )
            y[i] /= lower[i, i]
    return y


def back_substitution(upper: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Solve U x = y for an upper triangular U, from the last row up:

    x_i = (y_i - sum_{j > i} u_ij x_j) / u_ii.
    """
    n = upper.shape[0]
    x = np.array(y, dtype=np.float64)
    for i in range(n - 1, -1, -1):
        if upper[i, i] == 0:
            raise SingularMatrixError(
                f"the pivot of row {i + 1} is zero, so the matrix is singular: it has no inverse "
                "and the system has no solution or infinitely many."
            )
        x[i] = (x[i] - upper[i, i + 1 :] @ x[i + 1 :]) / upper[i, i]
    return x


def _name(value: float) -> str:
    return f"{value:.6g}"


def gaussian_elimination(
    a: object,
    b: object,
    pivoting: str = "partial",
    trace: list[Step] | None = None,
) -> np.ndarray:
    """Solve A x = b by reducing [A | b] to upper triangular form, then back substitution.

    `pivoting="partial"` swaps into the pivot position the row with the largest entry in absolute value
    of the column, which keeps every multiplier within [-1, 1]; `pivoting="none"` takes the pivots as
    they come, to show what goes wrong without the swaps. `b` may be a vector or a matrix whose columns
    are several right sides. When `trace` is a list, each stage is appended to it as a `Step`.
    """
    if pivoting not in ("partial", "none"):
        raise ShapeError(f'pivoting must be "partial" or "none", not "{pivoting}".')
    matrix = as_square(a)
    n = matrix.shape[0]
    side = as_right_side(b, n)
    augmented = np.hstack([matrix, side.reshape(n, -1)])

    for k in range(n):
        if pivoting == "partial":
            p = k + int(np.argmax(np.abs(augmented[k:, k])))
            if p != k:
                augmented[[k, p]] = augmented[[p, k]]
                if trace is not None:
                    trace.append(
                        Step(
                            "swap",
                            k,
                            (f"R{k + 1} <-> R{p + 1}",),
                            augmented.copy(),
                        )
                    )
        pivot = augmented[k, k]
        if pivot == 0:
            hint = (
                " Partial pivoting would look for a nonzero entry lower in the column."
                if pivoting == "none"
                else ""
            )
            raise SingularMatrixError(
                f"column {k + 1} has no nonzero pivot, so the matrix is singular.{hint}"
            )
        operations = []
        for i in range(k + 1, n):
            multiplier = augmented[i, k] / pivot
            if multiplier != 0:
                augmented[i, k:] -= multiplier * augmented[k, k:]
                operations.append(
                    f"R{i + 1} <- R{i + 1} - ({_name(multiplier)}) R{k + 1}"
                )
            augmented[i, k] = 0.0
        if trace is not None and operations:
            trace.append(Step("eliminate", k, tuple(operations), augmented.copy()))

    x = back_substitution(augmented[:, :n], augmented[:, n:])
    return x.reshape(side.shape)
