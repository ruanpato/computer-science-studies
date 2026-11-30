"""Every routine of the package against NumPy on random matrices drawn from a seed.

The matrices are well conditioned on purpose: a square A is G + n I for a Gaussian G, a least-squares A
is a tall Gaussian matrix, and a symmetric matrix has a spectrum with a clear gap at the top. With them the
differences from NumPy measure rounding only, and stay near eps = 2.2e-16 times the condition number.
"""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from linear_algebra.conditioning import condition_number
from linear_algebra.eigen import inverse_iteration, power_method, symmetric_eigenpairs
from linear_algebra.elimination import gaussian_elimination
from linear_algebra.least_squares import lstsq_normal, lstsq_qr
from linear_algebra.lu import determinant, inverse, lu_decompose, solve
from linear_algebra.qr import qr_decompose


def well_conditioned(rng: np.random.Generator, n: int) -> np.ndarray:
    return rng.standard_normal((n, n)) + n * np.eye(n)


def symmetric_with_gap(rng: np.random.Generator, n: int) -> np.ndarray:
    """Q diag(lambda) Q^T for a random orthogonal Q and lambda_i = +-n (3/4)^i: a positive largest
    eigenvalue, random signs for the others, and |lambda_{i+1} / lambda_i| = 3/4 throughout."""
    q, _ = np.linalg.qr(rng.standard_normal((n, n)))
    signs = np.concatenate([[1.0], rng.choice([-1.0, 1.0], n - 1)])
    values = n * 0.75 ** np.arange(n) * signs
    return q @ np.diag(values) @ q.T


def _relative(got: np.ndarray | float, want: np.ndarray | float) -> float:
    got = np.asarray(got, dtype=np.float64)
    want = np.asarray(want, dtype=np.float64)
    return float(np.max(np.abs(got - want)) / max(float(np.max(np.abs(want))), 1e-300))


def _up_to_sign(got: np.ndarray, want: np.ndarray) -> float:
    """The relative difference of two matrices whose columns may differ in sign."""
    signs = np.sign(np.sum(got * want, axis=0))
    signs[signs == 0] = 1.0
    return _relative(got * signs, want)


def _solve_elimination(rng: np.random.Generator, n: int) -> float:
    a, b = well_conditioned(rng, n), rng.standard_normal(n)
    return _relative(gaussian_elimination(a, b), np.linalg.solve(a, b))


def _solve_lu(rng: np.random.Generator, n: int) -> float:
    a, b = well_conditioned(rng, n), rng.standard_normal(n)
    return _relative(solve(a, b), np.linalg.solve(a, b))


def _lu_factors(rng: np.random.Generator, n: int) -> float:
    a = well_conditioned(rng, n)
    factors = lu_decompose(a)
    return _relative(factors.lower @ factors.upper, a[factors.perm])


def _determinant(rng: np.random.Generator, n: int) -> float:
    a = well_conditioned(rng, n)
    return _relative(determinant(a), np.linalg.det(a))


def _inverse(rng: np.random.Generator, n: int) -> float:
    a = well_conditioned(rng, n)
    return _relative(inverse(a), np.linalg.inv(a))


def _qr(rng: np.random.Generator, n: int) -> float:
    a = rng.standard_normal((n + n // 2 + 1, n))
    mine, (q, r) = qr_decompose(a), np.linalg.qr(a)
    return max(_up_to_sign(mine.q, q), _up_to_sign(mine.r.T, r.T))


def _lstsq(method: Callable) -> Callable:
    def compare(rng: np.random.Generator, n: int) -> float:
        a, b = rng.standard_normal((2 * n + 3, n)), rng.standard_normal(2 * n + 3)
        return _relative(method(a, b), np.linalg.lstsq(a, b, rcond=None)[0])

    return compare


def _power(rng: np.random.Generator, n: int) -> float:
    a = symmetric_with_gap(rng, n)
    want = np.linalg.eigvalsh(a)
    return _relative(power_method(a, tol=1e-13).value, want[np.argmax(np.abs(want))])


def _inverse_iteration(rng: np.random.Generator, n: int) -> float:
    a = symmetric_with_gap(rng, n)
    want = np.linalg.eigvalsh(a)
    target = want[np.argsort(-np.abs(want))[min(2, n - 1)]]
    shift = target + 0.01 * abs(target)
    return _relative(inverse_iteration(a, shift, tol=1e-13).value, target)


def _deflation(rng: np.random.Generator, n: int) -> float:
    a = symmetric_with_gap(rng, n)
    count = min(3, n)
    values, vectors = np.linalg.eigh(a)
    order = np.argsort(-np.abs(values))[:count]
    pairs = symmetric_eigenpairs(a, count, tol=1e-13)
    mine = np.column_stack([pair.vector for pair in pairs])
    return max(
        _relative([pair.value for pair in pairs], values[order]),
        _up_to_sign(mine, vectors[:, order]),
    )


def _condition(rng: np.random.Generator, n: int) -> float:
    a = well_conditioned(rng, n)
    return _relative(condition_number(a), np.linalg.cond(a, 1))


@dataclass(frozen=True)
class Routine:
    name: str
    reference: str
    trial: Callable[[np.random.Generator, int], float]


ROUTINES = [
    Routine("gaussian_elimination", "numpy.linalg.solve", _solve_elimination),
    Routine("lu solve", "numpy.linalg.solve", _solve_lu),
    Routine("lu factors", "P A = L U itself", _lu_factors),
    Routine("determinant", "numpy.linalg.det", _determinant),
    Routine("inverse", "numpy.linalg.inv", _inverse),
    Routine("qr_decompose", "numpy.linalg.qr, up to signs", _qr),
    Routine("lstsq_normal", "numpy.linalg.lstsq", _lstsq(lstsq_normal)),
    Routine("lstsq_qr", "numpy.linalg.lstsq", _lstsq(lstsq_qr)),
    Routine("power_method", "numpy.linalg.eigvalsh", _power),
    Routine("inverse_iteration", "numpy.linalg.eigvalsh", _inverse_iteration),
    Routine("symmetric_eigenpairs", "numpy.linalg.eigh, top 3", _deflation),
    Routine("condition_number", "numpy.linalg.cond(A, 1)", _condition),
]


@dataclass(frozen=True)
class Comparison:
    """The largest relative difference from NumPy over `trials` random matrices of each size."""

    routine: Routine
    worst: dict[int, float]


def compare_with_numpy(
    sizes: list[int], trials: int = 10, seed: int = 2026
) -> list[Comparison]:
    rng = np.random.default_rng(seed)
    results = []
    for routine in ROUTINES:
        worst = {}
        for n in sizes:
            worst[n] = max(routine.trial(rng, n) for _ in range(trials))
        results.append(Comparison(routine, worst))
    return results
