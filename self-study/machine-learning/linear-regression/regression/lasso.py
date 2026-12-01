"""Lasso by cyclic coordinate descent, with the duality gap as the stopping test, and its path.

The objective is scikit-learn's Lasso: P(w) = 1/(2n) ||y - X w||^2 + alpha ||w||_1, on centred X and y, so
the intercept is b = y-bar - x-bar^T w. With every other coordinate fixed, P is a parabola in w_j plus
alpha |w_j|, whose minimum is a soft threshold:

    rho_j = 1/n x_j^T (r + x_j w_j),   z_j = 1/n ||x_j||^2,   w_j = S(rho_j, alpha) / z_j,
    S(rho, alpha) = sign(rho) max(|rho| - alpha, 0).
"""

from dataclasses import dataclass

import numpy as np

from regression.closed_form import LinearModel, centre


def soft_threshold(rho: float, alpha: float) -> float:
    return float(np.sign(rho) * max(abs(rho) - alpha, 0.0))


def objective(Xc: np.ndarray, yc: np.ndarray, w: np.ndarray, alpha: float) -> float:
    r = yc - Xc @ w
    return float(r @ r) / (2 * len(yc)) + alpha * float(np.abs(w).sum())


def duality_gap(Xc: np.ndarray, yc: np.ndarray, w: np.ndarray, alpha: float) -> float:
    """P(w) - D(nu) >= 0 for the dual point nu = s r, with s = min(1, n alpha / ||X^T r||_inf).

    The dual of the Lasso is D(nu) = 1/n nu^T y - 1/(2n) ||nu||^2 over ||X^T nu||_inf <= n alpha; scaling
    the residual by s keeps nu feasible. The gap bounds how far P(w) is above the minimum.
    """
    n = len(yc)
    r = yc - Xc @ w
    largest = float(np.max(np.abs(Xc.T @ r))) if Xc.size else 0.0
    s = 1.0 if largest <= n * alpha else n * alpha / largest
    primal = float(r @ r) / (2 * n) + alpha * float(np.abs(w).sum())
    dual = s * float(r @ yc) / n - s * s * float(r @ r) / (2 * n)
    return primal - dual


def alpha_max(X: np.ndarray, y: np.ndarray) -> float:
    """The smallest alpha at which every coefficient is 0: ||X_c^T y_c||_inf / n."""
    Xc, yc, _, _ = centre(X, y)
    return float(np.max(np.abs(Xc.T @ yc))) / len(yc)


@dataclass(frozen=True)
class LassoRun:
    model: LinearModel
    sweeps: int
    gap: float
    converged: bool


def _descend(
    Xc: np.ndarray,
    yc: np.ndarray,
    alpha: float,
    w: np.ndarray,
    tol: float,
    max_sweeps: int,
) -> tuple[np.ndarray, int, float, bool]:
    n, d = Xc.shape
    z = np.sum(Xc * Xc, axis=0) / n
    r = yc - Xc @ w
    scale = max(float(yc @ yc) / (2 * n), np.finfo(float).tiny)
    gap = duality_gap(Xc, yc, w, alpha)
    for sweep in range(1, max_sweeps + 1):
        for j in range(d):
            if z[j] == 0:
                continue
            old = w[j]
            rho = float(Xc[:, j] @ r) / n + z[j] * old
            w[j] = soft_threshold(rho, alpha) / z[j]
            if w[j] != old:
                r -= Xc[:, j] * (w[j] - old)
        gap = duality_gap(Xc, yc, w, alpha)
        if gap <= tol * scale:
            return w, sweep, gap, True
    return w, max_sweeps, gap, False


def lasso(
    X: np.ndarray,
    y: np.ndarray,
    alpha: float,
    tol: float = 1e-12,
    max_sweeps: int = 100_000,
    start: np.ndarray | None = None,
) -> LassoRun:
    """Sweep the coordinates in order until the duality gap is at most tol times 1/(2n) ||y_c||^2."""
    if alpha < 0:
        raise ValueError(f"alpha must be 0 or more, not {alpha}")
    Xc, yc, x_mean, y_mean = centre(X, y)
    w = np.zeros(Xc.shape[1]) if start is None else np.array(start, dtype=float)
    w, sweeps, gap, converged = _descend(Xc, yc, alpha, w, tol, max_sweeps)
    return LassoRun(
        LinearModel(w, y_mean - float(x_mean @ w), sweeps), sweeps, gap, converged
    )


def lasso_path(
    X: np.ndarray, y: np.ndarray, alphas: np.ndarray, tol: float = 1e-12
) -> np.ndarray:
    """The Lasso coefficients for each alpha, one row per alpha, each run started from the one before
    (warm start), which is why the alphas are usually given from the largest down."""
    rows, w = [], None
    for a in alphas:
        run = lasso(X, y, float(a), tol=tol, start=w)
        w = run.model.coef_
        rows.append(w.copy())
    return np.array(rows)
