"""The charts, as SVG files written with matplotlib: the loss of gradient descent by batch size, the
regularisation paths of Ridge and Lasso, and the effect of feature scaling."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")

import matplotlib.pyplot as plt
import numpy as np

from regression.data import Dataset, MissingDatasetError, load
from regression.experiments import (
    STOCHASTIC,
    RegularisationPath,
    descent_curves,
    paths,
    prepare,
    scaling_experiment,
)

COLOURS = ["#2a6f97", "#c8553d", "#588157", "#8e6c8a", "#d4a017", "#4d4d4d"]


def _save(fig, path: Path) -> Path:
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path


def loss_chart(dataset: Dataset, folder: Path, seed: int, epochs: int = 60) -> Path:
    """J - J* after each epoch, on a log scale, for batch, mini-batch and stochastic descent."""
    p = prepare(dataset, seed)
    curves = descent_curves(
        p.X_train, p.y_train, [len(p.y_train), 32, 1], epochs, STOCHASTIC, seed
    )
    fig, ax = plt.subplots(figsize=(6, 4.2))
    for colour, curve in zip(COLOURS, curves, strict=False):
        ax.semilogy(
            np.arange(len(curve.gaps)),
            np.maximum(curve.gaps, 1e-16),
            color=colour,
            linewidth=2,
            label=f"{curve.label} ({curve.updates} updates)",
        )
    ax.set(
        xlabel="epoch (one pass over the training rows)",
        ylabel="J - J*",
        title=f"Gradient descent on {dataset.name}, standardised features",
    )
    ax.legend(fontsize=8)
    return _save(fig, folder / f"loss-{dataset.name}.svg")


def path_chart(path: RegularisationPath, dataset: Dataset, folder: Path) -> Path:
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    for j, name in enumerate(dataset.feature_names):
        ax.semilogx(
            path.alphas,
            path.coefs[:, j],
            color=COLOURS[j % len(COLOURS)],
            linestyle="-" if j < len(COLOURS) else "--",
            linewidth=1.8,
            label=name,
        )
    ax.axhline(0.0, color="#999999", linewidth=0.8)
    if path.kind == "lasso":
        ax.invert_xaxis()
    ax.set(
        xlabel="alpha" + (" (from alpha_max down)" if path.kind == "lasso" else ""),
        ylabel="coefficient on standardised features",
        title=f"{path.kind.capitalize()} path, {dataset.name}",
    )
    ax.legend(fontsize=7, loc="upper left", bbox_to_anchor=(1.01, 1.0))
    return _save(fig, folder / f"path-{path.kind}-{dataset.name}.svg")


def scaling_chart(dataset: Dataset, folder: Path, seed: int) -> Path:
    rows = scaling_experiment(dataset, seed, max_iterations=5000)
    fig, ax = plt.subplots(figsize=(6, 4.2))
    for colour, row in zip(COLOURS, rows, strict=False):
        ax.semilogy(
            np.arange(len(row.gaps)),
            np.maximum(row.gaps, 1e-16),
            color=colour,
            linewidth=2,
            label=f"{row.scaling}: kappa {row.kappa:.3g}",
        )
    ax.set(
        xlabel="iteration of batch descent, step 1/L",
        ylabel="J - J*",
        title=f"Feature scaling and convergence, {dataset.name}",
    )
    ax.legend(fontsize=8)
    return _save(fig, folder / f"scaling-{dataset.name}.svg")


def write_plots(folder: str, seed: int) -> tuple[list[Path], list[str]]:
    """Every chart; the airfoil ones only when its file has been fetched. Returns the files and the notes."""
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    written, notes = [], []
    pumpkins = load("pumpkin-fair")
    ridge_path, lasso_path = paths(prepare(pumpkins, seed))
    written += [
        path_chart(ridge_path, pumpkins, out),
        path_chart(lasso_path, pumpkins, out),
    ]
    written.append(loss_chart(load("ice-cream"), out, seed))
    try:
        airfoil = load("airfoil")
    except MissingDatasetError as error:
        notes.append(f"skipped the airfoil charts: {error}")
    else:
        written += [loss_chart(airfoil, out, seed), scaling_chart(airfoil, out, seed)]
        written += [path_chart(p, airfoil, out) for p in paths(prepare(airfoil, seed))]
    return written, notes
