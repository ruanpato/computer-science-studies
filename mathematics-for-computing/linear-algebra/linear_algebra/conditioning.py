"""Norms, condition numbers and two classic ill-conditioned examples: the Hilbert and the Lauchli matrices."""

from dataclasses import dataclass

import numpy as np

from linear_algebra.arrays import EPS, as_matrix, as_square
from linear_algebra.lu import inverse, solve


def norm_1(a: object) -> float:
    """||A||_1, the largest sum of absolute values in a column."""
    return float(np.max(np.sum(np.abs(as_matrix(a)), axis=0)))


def norm_inf(a: object) -> float:
    """||A||_inf, the largest sum of absolute values in a row."""
    return float(np.max(np.sum(np.abs(as_matrix(a)), axis=1)))


def condition_number(a: object, norm: str = "1") -> float:
    """kappa(A) = ||A|| ||A^-1||, in the 1-norm or the infinity norm, with A^-1 from the LU factors.

    A singular matrix gives infinity. For a very ill-conditioned matrix A^-1 is itself inaccurate, but its
    size, which is what kappa needs, is still right in order of magnitude.
    """
    norms = {"1": norm_1, "inf": norm_inf}
    if norm not in norms:
        raise ValueError(f'norm must be "1" or "inf", not "{norm}".')
    matrix = as_square(a)
    try:
        return norms[norm](matrix) * norms[norm](inverse(matrix))
    except ValueError:
        return float("inf")


def digits_at_risk(kappa: float) -> float:
    """log10(kappa): roughly how many of the 16 significant digits of a double the solution can lose."""
    return float(np.log10(kappa)) if np.isfinite(kappa) else float("inf")


def hilbert(n: int) -> np.ndarray:
    """H with h_ij = 1 / (i + j - 1), counting from 1: symmetric, positive definite and badly conditioned."""
    i = np.arange(1, n + 1)
    return 1.0 / (i[:, None] + i[None, :] - 1)


def lauchli(epsilon: float) -> np.ndarray:
    """The 3 x 2 matrix [[1, 1], [e, 0], [0, e]], whose A^T A = [[1 + e^2, 1], [1, 1 + e^2]] rounds to a
    singular matrix when e^2 < eps, while A itself has independent columns."""
    return np.array([[1.0, 1.0], [epsilon, 0.0], [0.0, epsilon]])


@dataclass(frozen=True)
class HilbertRow:
    """Solving H x = H 1 for x = (1, ..., 1): the condition number and the relative error of each solver."""

    n: int
    kappa: float
    error_elimination: float
    error_numpy: float


def relative_error(got: np.ndarray, want: np.ndarray) -> float:
    """||got - want||_inf / ||want||_inf."""
    return float(np.max(np.abs(got - want)) / np.max(np.abs(want)))


def hilbert_experiment(sizes: list[int]) -> list[HilbertRow]:
    """For each n, kappa_1(H_n) and the error in x when b = H_n 1 is solved by the LU of this package and by
    numpy.linalg.solve. The error grows with kappa, about kappa * eps, whichever solver is used."""
    rows = []
    for n in sizes:
        h = hilbert(n)
        x = np.ones(n)
        b = h @ x
        rows.append(
            HilbertRow(
                n,
                condition_number(h),
                relative_error(solve(h, b), x),
                relative_error(np.linalg.solve(h, b), x),
            )
        )
    return rows


def error_bound(kappa: float, n: int) -> float:
    """A generous bound for the relative error of a backward stable solver: n * kappa * eps."""
    return n * kappa * EPS
