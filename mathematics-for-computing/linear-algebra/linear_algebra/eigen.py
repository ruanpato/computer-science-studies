"""Eigenvalues by iteration: the power method, inverse iteration with a shift, and deflation for symmetric
matrices."""

from dataclasses import dataclass

import numpy as np

from linear_algebra.arrays import EPS, as_square, is_symmetric, norm2
from linear_algebra.errors import NotConvergedError, ShapeError, SingularMatrixError
from linear_algebra.lu import lu_decompose


@dataclass(frozen=True)
class EigenPair:
    """An eigenvalue, a unit eigenvector, and how the iteration got there.

    `residual` is ||A v - lambda v||_2 for the returned pair and `history` holds the estimate of lambda
    after each iteration. The vector has its entry of largest magnitude positive, so that runs agree.
    """

    value: float
    vector: np.ndarray
    iterations: int
    converged: bool
    residual: float
    history: tuple[float, ...]


def _start(n: int, start: object | None, seed: int) -> np.ndarray:
    if start is None:
        x = np.random.default_rng(seed).standard_normal(n)
    else:
        x = np.array(start, dtype=np.float64).reshape(-1)
        if x.shape != (n,):
            raise ShapeError(f"the start vector must have {n} entries, not {x.size}.")
    length = norm2(x)
    if length == 0:
        raise ShapeError("the start vector must not be zero.")
    return x / length


def _oriented(v: np.ndarray) -> np.ndarray:
    return -v if v[int(np.argmax(np.abs(v)))] < 0 else v


def _finish(
    a: np.ndarray,
    v: np.ndarray,
    value: float,
    iterations: int,
    converged: bool,
    history: list[float],
    name: str,
    strict: bool,
) -> EigenPair:
    v = _oriented(v)
    pair = EigenPair(
        value, v, iterations, converged, norm2(a @ v - value * v), tuple(history)
    )
    if not converged and strict:
        raise NotConvergedError(
            f"{name} did not converge in {iterations} iterations (residual {pair.residual:.3g}). "
            "The two largest eigenvalues may have the same size, or be too close; raise "
            "max_iterations, or try a shift with inverse iteration.",
            pair,
        )
    return pair


def power_method(
    a: object,
    tol: float = 1e-10,
    max_iterations: int = 10_000,
    start: object | None = None,
    seed: int = 0,
    strict: bool = True,
    floor: float = 0.0,
) -> EigenPair:
    """The eigenvalue of largest absolute value and its eigenvector, by repeated multiplication.

    x_{k+1} = A x_k / ||A x_k||, and lambda_k = x_k^T A x_k, the Rayleigh quotient of the unit x_k. The
    error shrinks like |lambda_2 / lambda_1|^k. The iteration stops when ||A x_k - lambda_k x_k|| <=
    tol * max(|lambda_k|, floor); a positive `floor` keeps the test meaningful for an eigenvalue near zero.
    With `strict`, a run that does not converge raises NotConvergedError, which carries
    the last estimate; otherwise the pair is returned with converged=False.
    """
    matrix = as_square(a)
    x = _start(matrix.shape[0], start, seed)
    history: list[float] = []
    value = 0.0
    for iteration in range(1, max_iterations + 1):
        y = matrix @ x
        value = float(x @ y)
        history.append(value)
        length = norm2(y)
        if length == 0:
            return _finish(matrix, x, 0.0, iteration, True, history, "", strict)
        if norm2(y - value * x) <= tol * max(abs(value), floor):
            return _finish(matrix, x, value, iteration, True, history, "", strict)
        x = y / length
    return _finish(
        matrix, x, value, max_iterations, False, history, "The power method", strict
    )


def inverse_iteration(
    a: object,
    shift: float,
    tol: float = 1e-10,
    max_iterations: int = 1_000,
    start: object | None = None,
    seed: int = 0,
    strict: bool = True,
) -> EigenPair:
    """The eigenvalue closest to `shift`, by the power method on (A - shift I)^-1.

    The eigenvalues of (A - sI)^-1 are 1 / (lambda_i - s), so the one nearest s dominates. A - sI is
    factored once by LU and each iteration solves with the factors. A shift equal to an eigenvalue makes
    A - sI singular; it is then moved by a few units of rounding.
    """
    matrix = as_square(a)
    n = matrix.shape[0]
    scale = max(float(np.max(np.abs(matrix))), 1.0)
    for attempt in range(5):
        moved = shift + attempt * 1e3 * EPS * scale * (1 + abs(shift))
        factors = lu_decompose(matrix - moved * np.eye(n))
        if np.all(np.diag(factors.upper) != 0):
            break
    else:
        raise SingularMatrixError(
            f"A - {shift:g} I stayed singular after moving the shift; try another shift."
        )
    x = _start(n, start, seed)
    history: list[float] = []
    value = 0.0
    for iteration in range(1, max_iterations + 1):
        y = factors.solve(x)
        x = y / norm2(y)
        ax = matrix @ x
        value = float(x @ ax)
        history.append(value)
        if norm2(ax - value * x) <= tol * max(abs(value), 1.0):
            return _finish(matrix, x, value, iteration, True, history, "", strict)
    return _finish(
        matrix, x, value, max_iterations, False, history, "Inverse iteration", strict
    )


def symmetric_eigenpairs(
    a: object,
    count: int,
    tol: float = 1e-10,
    max_iterations: int = 100_000,
    seed: int = 0,
) -> list[EigenPair]:
    """The `count` eigenpairs of largest |lambda| of a symmetric matrix, by the power method and deflation.

    After finding (lambda_1, v_1), Hotelling's deflation B = A - lambda_1 v_1 v_1^T keeps the other
    eigenpairs of A and sends lambda_1 to 0, so the power method on B finds the next one. Each value and
    residual is reported for A itself, and each new vector is made orthogonal to the earlier ones, so that
    rounding does not bring them back. For a covariance matrix these are the first principal components.
    """
    matrix = as_square(a)
    if not is_symmetric(matrix):
        raise ShapeError(
            "deflation here needs a symmetric matrix; use the power method or inverse iteration."
        )
    n = matrix.shape[0]
    if not 1 <= count <= n:
        raise ShapeError(f"count must be from 1 to {n}, not {count}.")
    deflated = matrix.copy()
    pairs: list[EigenPair] = []
    for index in range(count):
        found = power_method(
            deflated,
            tol,
            max_iterations,
            seed=seed + index,
            floor=abs(pairs[0].value) if pairs else 0.0,
        )
        v = found.vector
        for earlier in pairs:
            v = v - (earlier.vector @ v) * earlier.vector
        v = v / norm2(v)
        pair = _finish(
            matrix,
            v,
            float(v @ matrix @ v),
            found.iterations,
            True,
            list(found.history),
            "",
            strict=False,
        )
        pairs.append(pair)
        deflated = deflated - pair.value * np.outer(pair.vector, pair.vector)
    return pairs
