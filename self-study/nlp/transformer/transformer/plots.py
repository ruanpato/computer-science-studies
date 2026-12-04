"""The charts as SVG files, with matplotlib: the losses of a training and the attention of every head."""

from collections.abc import Sequence
from pathlib import Path

import matplotlib

matplotlib.use("svg")

import matplotlib.pyplot as plt
import numpy as np

from transformer.training import Run

BLUE, ORANGE = "#2a78d6", "#eb6834"
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e1e0d9", "#fcfcfb"
LOOK = {
    "axes.axisbelow": True,
    "axes.edgecolor": "#c3c2b7",
    "axes.facecolor": SURFACE,
    "axes.labelcolor": MUTED,
    "axes.titlecolor": INK,
    "axes.titlesize": 10,
    "figure.facecolor": SURFACE,
    "font.size": 9,
    "grid.color": GRID,
    "grid.linewidth": 0.7,
    "legend.frameon": False,
    "lines.linewidth": 2.0,
    "svg.hashsalt": "transformer",
    "xtick.color": MUTED,
    "ytick.color": MUTED,
}


def _save(fig, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)
    return path


def curves_chart(path: Path, run: Run, title: str) -> Path:
    """The two losses against the steps, with the step whose weights were kept."""
    steps, train, held = zip(*run.curve, strict=True)
    with plt.rc_context(LOOK):
        fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
        ax.grid(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.plot(steps, train, color=BLUE, label="training (with dropout)")
        ax.plot(steps, held, color=ORANGE, linestyle="--", label="validation")
        ax.axvline(run.best, color=MUTED, linewidth=1, linestyle=":")
        ax.annotate("kept", (run.best, max(train)), xytext=(4, 0), textcoords="offset points", color=MUTED)  # fmt: skip
        ax.set(title=title, xlabel="step", ylabel="loss (nats per token)")
        ax.legend()
        return _save(fig, path)


def attention_chart(path: Path, maps: np.ndarray, names: Sequence[str]) -> Path:
    """One square for each head (column) of each layer (row): dark where a position (row) looks (column)."""
    layers, heads, t, _ = maps.shape
    side = max(3.0, 0.16 * t)
    with plt.rc_context(LOOK):
        fig, axes = plt.subplots(
            layers,
            heads,
            figsize=(side * heads, side * layers),
            squeeze=False,
            layout="constrained",
        )
        for layer, head in np.ndindex(layers, heads):
            ax = axes[layer, head]
            drawn = ax.imshow(maps[layer, head], cmap="Blues", vmin=0, vmax=1)
            ax.set_title(f"layer {layer + 1}, head {head + 1}")
            ax.set_xticks(range(t), names, rotation=90, fontsize=6)
            ax.set_yticks(range(t), names, fontsize=6)
        fig.colorbar(drawn, ax=axes, shrink=0.5, label="attention weight")
        return _save(fig, path)
