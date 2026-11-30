"""Charts written to SVG or PNG files with matplotlib, which is imported only when a chart is asked for."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from collections.abc import Sequence

    from neuralnet.data import Dataset
    from neuralnet.network import Network


def _pyplot():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    return plt


def save_loss_plot(series: dict[str, Sequence[float]], path, title: str, log: bool = False) -> Path:
    """One line per curve, the loss against the epoch."""
    plt = _pyplot()
    fig, ax = plt.subplots(figsize=(7, 4))
    for name, values in series.items():
        ax.plot(range(len(values)), values, label=name, linewidth=1.6)
    ax.set_xlabel("epoch")
    ax.set_ylabel("loss")
    if log:
        ax.set_yscale("log")
    ax.set_title(title)
    ax.grid(alpha=0.3)
    if len(series) > 1:
        ax.legend()
    return _save(fig, path)


def save_boundary_plot(
    snapshots: Sequence[tuple[int, Network]], data: Dataset, path, extent: float = 1.5
) -> Path:
    """The predicted class over the plane at each snapshot, with the training points on top."""
    plt = _pyplot()
    fig, axes = plt.subplots(1, len(snapshots), figsize=(3.2 * len(snapshots), 3.4), squeeze=False)
    grid = np.linspace(-extent, extent, 201)
    gx, gy = np.meshgrid(grid, grid)
    points = np.column_stack([gx.ravel(), gy.ravel()])
    for ax, (epoch, net) in zip(axes[0], snapshots, strict=True):
        probability = net.forward(points)[:, -1].reshape(gx.shape)
        ax.contourf(gx, gy, probability, levels=np.linspace(0, 1, 11), cmap="BrBG", alpha=0.8)
        ax.contour(gx, gy, probability, levels=[0.5], colors="black", linewidths=1)
        for label, marker in ((0, "x"), (1, "o")):
            rows = data.labels == label
            ax.scatter(*data.raw[rows].T, s=8, marker=marker, c="black", linewidths=0.6)
        ax.set_title(f"epoch {epoch}")
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
    fig.suptitle(data.description)
    return _save(fig, path)


def _save(fig, path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path)
    _pyplot().close(fig)
    return path
