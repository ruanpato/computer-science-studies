"""Gauss-Seidel for A x = b, and what can be known before running it about whether it converges.

Split A = L + D + U into its strictly lower part, its diagonal and its strictly upper part. One sweep solves
(L + D) x_new = b - U x_old, so the error is multiplied by T = -(L + D)^-1 U: it vanishes from every starting
point exactly when the spectral radius of T is below 1.
"""

import math
from dataclasses import dataclass
from itertools import pairwise

import numpy as np
from linear_algebra import (
    NotPositiveDefiniteError,
    cholesky,
    forward_substitution,
    norm_inf,
)
from linear_algebra.arrays import as_right_side, as_square, is_symmetric

from numerical_methods.errors import (
    DivergedError,
    InvalidInputError,
    NotConvergedError,
    ZeroDiagonalError,
)

GROWTH_LIMIT = 1e12  # a residual this many times the first one will not come back


@dataclass(frozen=True)
class Convergence:
    """What the matrix says about Gauss-Seidel before the first sweep."""

    dominant: bool  # strictly diagonally dominant by rows: converges
    positive_definite: bool  # symmetric positive definite: converges
    spectral_radius: float  # of T: converges if and only if it is below 1

    @property
    def converges(self) -> bool:
        return self.dominant or self.positive_definite or self.spectral_radius < 1

    @property
    def sweeps_per_digit(self) -> float:
        """About how many sweeps divide the error by ten."""
        if self.spectral_radius == 0:
            return 1.0
        if self.spectral_radius >= 1:
            return math.inf
        return -1 / math.log10(self.spectral_radius)


@dataclass(frozen=True)
class Sweeps:
    """The solution, with every iterate (the start is `history[0]`) and the size of each residual."""

    x: np.ndarray
    history: tuple[np.ndarray, ...]
    residuals: tuple[float, ...]

    @property
    def sweeps(self) -> int:
        return len(self.history) - 1


def _with_diagonal(a: object) -> np.ndarray:
    matrix = as_square(a)
    zeros = np.flatnonzero(np.diag(matrix) == 0)
    if zeros.size:
        raise ZeroDiagonalError(
            f"The diagonal entry of row {zeros[0] + 1} is 0, and Gauss-Seidel divides by it. Reorder the "
            "equations so that no diagonal entry is 0, or use an elimination."
        )
    return matrix


def is_dominant(a: object) -> bool:
    """Whether in every row the diagonal entry is larger than the sum of all the others, in absolute value."""
    size = np.abs(as_square(a))
    diagonal = np.diag(size)
    return bool(np.all(diagonal > size.sum(axis=1) - diagonal))


def dominant_order(a: object) -> list[int] | None:
    """The order of the rows that makes the matrix strictly diagonally dominant, or None when there is none.

    In a dominant matrix the diagonal entry is the largest of its row, so each row can go to one place only.
    """
    matrix = as_square(a)
    places = np.argmax(np.abs(matrix), axis=1)
    order = [int(row) for row in np.argsort(places)]
    return order if is_dominant(matrix[order]) else None


def iteration_matrix(a: object) -> np.ndarray:
    """T = -(L + D)^-1 U, which multiplies the error in each sweep, one column of U at a time."""
    matrix = _with_diagonal(a)
    return -forward_substitution(np.tril(matrix), np.triu(matrix, 1))


def spectral_radius(matrix: object, squarings: int = 40) -> float:
    """The largest |eigenvalue|, as the limit of ||T^k||^(1/k), with k = 2^squarings by repeated squaring.

    The power method of linear_algebra needs one real eigenvalue ahead of the others; this limit also holds
    when the largest ones are a complex pair. The powers are rescaled, and the scales kept as a logarithm.
    """
    power = as_square(matrix)
    logarithm = 0.0
    for step in range(squarings + 1):
        size = norm_inf(power)
        if size == 0:
            return 0.0
        logarithm += math.log(size) / 2.0**step
        power = power / size
        power = power @ power
    return math.exp(logarithm)


def convergence(a: object) -> Convergence:
    """The two sufficient conditions and the exact one. The last costs about 40 matrix products, more than
    solving the system by elimination: it is here to explain what happens, not to decide whether to iterate."""
    matrix = _with_diagonal(a)
    definite = is_symmetric(matrix)
    if definite:
        try:
            cholesky(matrix)
        except NotPositiveDefiniteError:
            definite = False
    return Convergence(
        is_dominant(matrix), definite, spectral_radius(iteration_matrix(matrix))
    )


def gauss_seidel(
    a: object,
    b: object,
    x0: object = None,
    tol: float = 1e-12,
    max_sweeps: int = 10_000,
) -> Sweeps:
    """Solve A x = b by sweeps that use each new component at once.

    It stops when max |b - A x| <= tol (||A|| max |x| + max |b|), in the infinity norm: x is then the exact
    solution of a system whose entries differ from A and b by a relative `tol`. How far x is from the
    solution of A x = b itself depends on the condition number of A.
    """
    matrix = _with_diagonal(a)
    n = len(matrix)
    side = as_right_side(b, n)
    if side.ndim != 1:
        raise InvalidInputError("Gauss-Seidel solves one right side at a time.")
    if not tol > 0 or max_sweeps < 1:
        raise InvalidInputError(
            "The tolerance must be above 0 and the limit of sweeps at least 1."
        )
    x = np.zeros(n) if x0 is None else as_right_side(x0, n, "x0")
    size, largest_side = norm_inf(matrix), float(np.max(np.abs(side)))

    history = [x.copy()]
    residuals = [float(np.max(np.abs(side - matrix @ x)))]
    while residuals[-1] > tol * (size * float(np.max(np.abs(x))) + largest_side):
        if len(history) > max_sweeps:
            raise NotConvergedError(
                f"Gauss-Seidel did not reach the tolerance {tol:g} in {max_sweeps} sweeps. Allow more, or use "
                "an elimination.",
                Sweeps(x, tuple(history), tuple(residuals)),
            )
        with np.errstate(over="ignore", invalid="ignore"):
            for i in range(n):
                others = matrix[i, :i] @ x[:i] + matrix[i, i + 1 :] @ x[i + 1 :]
                x[i] = (side[i] - others) / matrix[i, i]
            residual = float(np.max(np.abs(side - matrix @ x)))
        history.append(x.copy())
        residuals.append(residual)
        if not residual <= GROWTH_LIMIT * residuals[0]:
            raise DivergedError(
                f"Gauss-Seidel diverged: after {len(history) - 1} sweeps the residual is {residual:.1e}, and it "
                f"started at {residuals[0]:.1e}. The spectral radius of its iteration matrix is 1 or more; "
                "another order of the equations may help, and an elimination always does.",
                Sweeps(x, tuple(history), tuple(residuals)),
            )
    return Sweeps(x, tuple(history), tuple(residuals))


def observed_rate(history: tuple[np.ndarray, ...], solution: np.ndarray) -> float:
    """The factor by which a sweep multiplies the error, as the median over the second half of the sweeps
    whose error is still well above rounding."""
    errors = [float(np.max(np.abs(x - solution))) for x in history]
    floor = 1e4 * np.finfo(float).eps * float(np.max(np.abs(solution)))
    clean = [e for e in errors if e > floor]
    ratios = [after / before for before, after in pairwise(clean)]
    return float(np.median(ratios[len(ratios) // 2 :]))
