"""SVG charts with matplotlib, written at run time: the timing against NumPy and the Hilbert errors."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")

import matplotlib.pyplot as plt

from linear_algebra.conditioning import HilbertRow, error_bound
from linear_algebra.timing import TimingRow


def _save(figure: plt.Figure, folder: str, name: str) -> Path:
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=True)
    target = path / name
    plt.rcParams["svg.hashsalt"] = "linear-algebra"
    figure.savefig(target, metadata={"Date": None})
    plt.close(figure)
    return target


def timing_chart(rows: list[TimingRow], folder: str) -> Path:
    figure, axes = plt.subplots(figsize=(7, 4.5))
    sizes = [row.n for row in rows]
    axes.loglog(
        sizes, [row.elimination for row in rows], "o-", label="gaussian_elimination"
    )
    axes.loglog(sizes, [row.lu for row in rows], "s-", label="lu solve")
    axes.loglog(sizes, [row.numpy for row in rows], "^-", label="numpy.linalg.solve")
    axes.set_xlabel("n")
    axes.set_ylabel("seconds, best of the runs")
    axes.set_title("Solving A x = b as n grows")
    axes.grid(True, which="both", alpha=0.3)
    axes.legend()
    return _save(figure, folder, "timing.svg")


def conditioning_chart(rows: list[HilbertRow], folder: str) -> Path:
    figure, axes = plt.subplots(figsize=(7, 4.5))
    kappas = [row.kappa for row in rows]
    axes.loglog(
        kappas,
        [max(row.error_elimination, 1e-17) for row in rows],
        "o-",
        label="LU of this package",
    )
    axes.loglog(
        kappas,
        [max(row.error_numpy, 1e-17) for row in rows],
        "^-",
        label="numpy.linalg.solve",
    )
    axes.loglog(
        kappas,
        [error_bound(row.kappa, row.n) for row in rows],
        "--",
        label="n kappa eps",
    )
    for row in rows:
        axes.annotate(
            f"n={row.n}", (row.kappa, max(row.error_elimination, 1e-17)), fontsize=7
        )
    axes.set_xlabel("kappa_1(H_n)")
    axes.set_ylabel("relative error of x")
    axes.set_title("Hilbert matrices: the error follows the condition number")
    axes.grid(True, which="both", alpha=0.3)
    axes.legend()
    return _save(figure, folder, "conditioning.svg")
