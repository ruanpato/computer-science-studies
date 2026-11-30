"""The time to solve A x = b by the elimination and the LU of this package and by numpy.linalg.solve."""

import time
from collections.abc import Callable
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass

import numpy as np

from linear_algebra.elimination import gaussian_elimination
from linear_algebra.formatting import Style
from linear_algebra.lu import solve


@dataclass(frozen=True)
class TimingRow:
    """The best of several runs, in seconds, for one size n."""

    n: int
    elimination: float
    lu: float
    numpy: float


def best_time(work: Callable[[], object], repeat: int) -> float:
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        work()
        best = min(best, time.perf_counter() - start)
    return best


def one_blas_thread() -> AbstractContextManager[object]:
    """Limit the BLAS under NumPy to one thread, with threadpoolctl when it is installed.

    All three solvers then run on one core; with many threads, OpenBLAS can spend more time starting and
    synchronising them than computing, on small matrices in a container.
    """
    try:
        from threadpoolctl import threadpool_limits
    except ImportError:
        return nullcontext()
    return threadpool_limits(limits=1, user_api="blas")


def time_solvers(
    sizes: list[int], repeat: int = 3, seed: int = 2026
) -> list[TimingRow]:
    rng = np.random.default_rng(seed)
    with one_blas_thread():
        return [_time_one(rng, n, repeat) for n in sizes]


def _time_one(rng: np.random.Generator, n: int, repeat: int) -> TimingRow:
    a = rng.standard_normal((n, n)) + n * np.eye(n)
    b = rng.standard_normal(n)
    return TimingRow(
        n,
        best_time(lambda: gaussian_elimination(a, b), repeat),
        best_time(lambda: solve(a, b), repeat),
        best_time(lambda: np.linalg.solve(a, b), repeat),
    )


def timing_lines(rows: list[TimingRow], style: Style) -> list[str]:
    lines = [
        style.bold(
            "Seconds to solve A x = b, the best of the runs, on one BLAS thread"
        ),
        style.bold(
            f"{'n':>6}{'elimination':>14}{'LU':>12}{'numpy':>12}{'LU / numpy':>12}"
        ),
    ]
    for row in rows:
        ratio = row.lu / row.numpy if row.numpy > 0 else float("inf")
        lines.append(
            f"{row.n:>6}{row.elimination:>14.2e}{row.lu:>12.2e}{row.numpy:>12.2e}{ratio:>12.0f}"
        )
    lines += [
        "",
        "Elimination makes one row operation at a time, about n^2 / 2 steps of Python; LU updates a whole",
        "block per column, n steps; NumPy calls LAPACK, compiled and blocked for the cache. All three do",
        "about 2 n^3 / 3 floating-point operations.",
    ]
    return lines
