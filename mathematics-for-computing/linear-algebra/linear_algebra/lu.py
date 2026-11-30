"""LU factorisation with partial pivoting, P A = L U, and what it gives: solutions, determinant and inverse."""

from dataclasses import dataclass

import numpy as np

from linear_algebra.arrays import as_right_side, as_square
from linear_algebra.elimination import back_substitution, forward_substitution


@dataclass(frozen=True)
class LU:
    """The factors of P A = L U.

    `perm` lists, for each row of L U, the row of A it came from, so that A[perm] = L @ U; `swaps` counts
    the row exchanges, whose parity gives the sign of the determinant.
    """

    lower: np.ndarray
    upper: np.ndarray
    perm: np.ndarray
    swaps: int

    @property
    def permutation(self) -> np.ndarray:
        """The permutation matrix P, with P @ A == L @ U."""
        n = len(self.perm)
        p = np.zeros((n, n))
        p[np.arange(n), self.perm] = 1.0
        return p

    def solve(self, b: object) -> np.ndarray:
        """Solve A x = b: L y = P b by forward substitution, then U x = y by back substitution."""
        side = as_right_side(b, len(self.perm))
        y = forward_substitution(self.lower, side[self.perm], unit_diagonal=True)
        return back_substitution(self.upper, y)

    def determinant(self) -> float:
        """det A = (-1)^swaps * u_11 u_22 ... u_nn, since det P = (-1)^swaps and det L = 1."""
        sign = -1.0 if self.swaps % 2 else 1.0
        return sign * float(np.prod(np.diag(self.upper)))

    def inverse(self) -> np.ndarray:
        """A^-1, solving A X = I column by column with the same factors."""
        return self.solve(np.eye(len(self.perm)))


def lu_decompose(a: object) -> LU:
    """Factor P A = L U by Gaussian elimination, keeping the multipliers in L.

    At step k the row with the largest |entry| of column k, from row k down, is swapped into row k; then
    l_ik = u_ik / u_kk and row i of U loses l_ik times row k, for every i > k. A singular matrix still has
    the factorisation, with a zero on the diagonal of U: `solve` and `inverse` refuse it and `determinant`
    gives 0.
    """
    upper = as_square(a)
    n = upper.shape[0]
    lower = np.eye(n)
    perm = np.arange(n)
    swaps = 0
    for k in range(n - 1):
        p = k + int(np.argmax(np.abs(upper[k:, k])))
        if p != k:
            upper[[k, p]] = upper[[p, k]]
            lower[[k, p], :k] = lower[[p, k], :k]
            perm[[k, p]] = perm[[p, k]]
            swaps += 1
        if upper[k, k] == 0:
            continue
        lower[k + 1 :, k] = upper[k + 1 :, k] / upper[k, k]
        upper[k + 1 :, k:] -= np.outer(lower[k + 1 :, k], upper[k, k:])
        upper[k + 1 :, k] = 0.0
    return LU(lower, upper, perm, swaps)


def solve(a: object, b: object) -> np.ndarray:
    """Solve A x = b through the LU factorisation; `b` may hold several right sides as columns."""
    return lu_decompose(a).solve(b)


def determinant(a: object) -> float:
    return lu_decompose(a).determinant()


def inverse(a: object) -> np.ndarray:
    return lu_decompose(a).inverse()
