"""The singular value decomposition by one-sided Jacobi rotations, after a QR factorisation."""

from math import copysign, hypot, sqrt
from typing import NamedTuple

import numpy as np

from clusters import siblings  # noqa: F401  (puts linear_algebra on the path)

from linear_algebra import NotConvergedError, qr_decompose  # isort: skip

EPS = np.finfo(float).eps


class SVD(NamedTuple):
    """A = U diag(s) V^T, with s from the largest to the smallest and the right singular vectors in the rows of
    `vt`. A column of `u` that belongs to a singular value of 0 is left at zero."""

    u: np.ndarray
    s: np.ndarray
    vt: np.ndarray


def svd(A: np.ndarray, max_sweeps: int = 60) -> SVD:
    """Rotate pairs of columns of A until all of them are orthogonal: A V = U diag(s).

    For the columns p and q, the rotation by the angle with tan(2 angle) = 2 p.q / (q.q - p.p) makes them
    orthogonal. A sweep visits every pair; the later rotations undo a little of the earlier ones, and after a few
    sweeps nothing is left to rotate. The QR factorisation comes first, so that the rotations work on the small
    triangle R, which has the singular values of A. The products A^T A are never formed, and the small singular
    values keep their digits.
    """
    A = np.asarray(A, dtype=float)
    if A.shape[0] < A.shape[1]:
        u, s, vt = svd(A.T, max_sweeps)
        return SVD(vt.T, s, u.T)
    factors = qr_decompose(A)
    # The columns of R and of V are kept as rows, which lie together in memory.
    work, v = factors.r.T.copy(), np.eye(A.shape[1])
    n = len(work)
    for _ in range(max_sweeps):
        rotated = False
        for i in range(n - 1):
            for j in range(i + 1, n):
                a, b = work[i], work[j]
                aa, bb, ab = float(a @ a), float(b @ b), float(a @ b)
                if abs(ab) <= n * EPS * sqrt(aa * bb):
                    continue
                rotated = True
                zeta = (bb - aa) / (2 * ab)
                t = copysign(1.0, zeta) / (abs(zeta) + hypot(1.0, zeta))
                c = 1 / hypot(1.0, t)
                rotation = np.array([[c, -c * t], [c * t, c]])
                work[[i, j]] = rotation @ work[[i, j]]
                v[[i, j]] = rotation @ v[[i, j]]
        if not rotated:
            break
    else:
        raise NotConvergedError(
            f"the columns were not orthogonal after {max_sweeps} sweeps", work
        )
    s = np.sqrt(np.sum(work * work, axis=1))
    order = np.argsort(-s, kind="stable")
    s = s[order]
    unit = np.divide(
        work[order], s[:, np.newaxis], out=np.zeros_like(work), where=s[:, None] > 0
    )
    return SVD(factors.q @ unit.T, s, v[order])
