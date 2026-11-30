"""QR factorisation by Householder reflections: A = Q R with orthonormal columns in Q and R upper triangular."""

from dataclasses import dataclass

import numpy as np

from linear_algebra.arrays import as_matrix, norm2
from linear_algebra.errors import ShapeError


@dataclass(frozen=True)
class QR:
    """The factors of A = Q R; for an m x n matrix with m >= n, `q` is m x n and `r` is n x n (reduced form),
    or m x m and m x n (complete form)."""

    q: np.ndarray
    r: np.ndarray


def householder_vector(x: np.ndarray) -> tuple[np.ndarray, float] | None:
    """The unit vector v and the value alpha such that (I - 2 v v^T) x = alpha e_1.

    alpha = -sign(x_1) ||x||, the choice that adds two numbers of the same sign in v_1 = x_1 - alpha and
    so never cancels. Returns None when x is zero and there is nothing to reflect.
    """
    length = norm2(x)
    if length == 0:
        return None
    alpha = -length if x[0] >= 0 else length
    v = x.copy()
    v[0] -= alpha
    size = norm2(v)
    if size == 0:
        return None
    return v / size, alpha


def qr_decompose(a: object, mode: str = "reduced") -> QR:
    """Factor A = Q R by applying one Householder reflection H_k per column.

    H_k = I - 2 v_k v_k^T zeroes column k below the diagonal; R = H_n ... H_1 A and Q = H_1 ... H_n, built
    by multiplying the reflections into the identity from the right. Needs m >= n rows.
    """
    if mode not in ("reduced", "complete"):
        raise ShapeError(f'mode must be "reduced" or "complete", not "{mode}".')
    r = as_matrix(a)
    m, n = r.shape
    if m < n:
        raise ShapeError(
            f"QR here needs at least as many rows as columns, not {m} x {n}; factor the transpose."
        )
    q = np.eye(m)
    for k in range(min(m - 1, n)):
        reflection = householder_vector(r[k:, k])
        if reflection is None:
            continue
        v, alpha = reflection
        r[k:, k:] -= 2.0 * np.outer(v, v @ r[k:, k:])
        r[k, k] = alpha
        r[k + 1 :, k] = 0.0
        q[:, k:] -= 2.0 * np.outer(q[:, k:] @ v, v)
    if mode == "complete":
        return QR(q, r)
    return QR(q[:, :n].copy(), r[:n, :].copy())
