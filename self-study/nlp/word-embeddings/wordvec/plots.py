"""The charts as SVG files, with matplotlib: the curves of a training and the map of chosen words on two principal
components, which come from self-study/machine-learning/clustering-and-mixtures."""

from collections.abc import Sequence
from pathlib import Path

import matplotlib

matplotlib.use("svg")

import matplotlib.pyplot as plt
import numpy as np

from wordvec import siblings  # noqa: F401  (puts clusters on the path)
from wordvec.evaluation import Pair
from wordvec.runs import Run, groups_of, relations_of
from wordvec.vectors import Vectors

from clusters.pca import PCA  # isort: skip

BLUE, ORANGE, AQUA, PURPLE, GOLD = "#2a78d6", "#eb6834", "#1baf7a", "#8a5cd6", "#b88a00"
PINK, GREY = "#cf4b8b", "#6b7280"
COLOURS = (BLUE, ORANGE, AQUA, PURPLE, GOLD, PINK, GREY)
MARKERS = ("o", "^", "s", "D", "v", "P", "X")
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e1e0d9", "#fcfcfb"
LOOK = {
    "axes.axisbelow": True,
    "axes.edgecolor": "#c3c2b7",
    "axes.facecolor": SURFACE,
    "axes.grid": True,
    "axes.labelcolor": MUTED,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.titlecolor": INK,
    "axes.titlesize": 10,
    "figure.facecolor": SURFACE,
    "font.size": 9,
    "grid.color": GRID,
    "grid.linewidth": 0.7,
    "legend.frameon": False,
    "lines.linewidth": 2.0,
    "lines.markersize": 5,
    "svg.hashsalt": "word-embeddings",
    "xtick.color": MUTED,
    "ytick.color": MUTED,
}
PAIRS_SHOWN = 12  # of the first relation of the corpus


def _save(fig, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)


def project(vectors: Vectors, words: Sequence[str]) -> tuple[np.ndarray, np.ndarray]:
    """The coordinates of the words, with vectors of length 1, on their first two principal components, and the share of
    the variance that each component explains."""
    unit = np.array([vectors.unit[vectors.number(word)] for word in words], dtype=float)
    pca = PCA(2).fit(unit)
    return pca.transform(unit), pca.ratio_


def _name_axes(ax, ratio: np.ndarray, title: str) -> None:
    ax.set(
        title=title,
        xlabel=f"component 1 ({ratio[0]:.0%} of the variance)",
        ylabel=f"component 2 ({ratio[1]:.0%})",
    )
    ax.margins(0.12)


def _write(ax, words: Sequence[str], at: np.ndarray) -> None:
    for word, (x, y) in zip(words, at, strict=True):
        ax.annotate(
            word,
            (x, y),
            xytext=(4, 3),
            textcoords="offset points",
            fontsize=7.5,
            color=INK,
        )


def draw_groups(ax, vectors: Vectors, groups: dict[str, tuple[str, ...]]) -> None:
    """Each word as a point with the colour and the mark of its group."""
    known = {
        name: [word for word in group if word in vectors]
        for name, group in groups.items()
    }
    at, ratio = project(vectors, [word for group in known.values() for word in group])
    first = 0
    for k, (name, group) in enumerate(known.items()):
        here = at[first : first + len(group)]
        ax.scatter(
            *here.T, s=26, color=COLOURS[k % 7], marker=MARKERS[k % 7], label=name
        )
        _write(ax, group, here)
        first += len(group)
    ax.legend(fontsize=8)
    _name_axes(ax, ratio, "Groups of words on two principal components")


def draw_pairs(ax, vectors: Vectors, relation: str, pairs: Sequence[Pair]) -> None:
    """Each pair of a relation as an arrow. When the relation is an offset, the arrows are parallel."""
    pairs = [(a, b) for a, b in pairs if a in vectors and b in vectors][:PAIRS_SHOWN]
    words = [a for a, _ in pairs] + [b for _, b in pairs]
    at, ratio = project(vectors, words)
    starts, ends = at[: len(pairs)], at[len(pairs) :]
    for start, end in zip(starts, ends, strict=True):
        ax.annotate(
            "",
            end,
            start,
            arrowprops={
                "arrowstyle": "->",
                "color": MUTED,
                "linewidth": 1,
                "alpha": 0.7,
            },
        )
    ax.scatter(*starts.T, s=26, color=BLUE, marker="o")
    ax.scatter(*ends.T, s=26, color=ORANGE, marker="^")
    _write(ax, words, at)
    _name_axes(ax, ratio, f"The relation “{relation}” as arrows")


def map_chart(path: Path, vectors: Vectors, corpus: str) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14, 6.5))
    draw_groups(axes[0], vectors, groups_of(corpus))
    relation, pairs = next(iter(relations_of(corpus).items()))
    draw_pairs(axes[1], vectors, relation, pairs)
    _save(fig, path)


def curves_chart(path: Path, run: Run) -> None:
    """The loss and, below it, the analogies solved, against the share of the training done."""
    fig, axes = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
    done, loss = zip(*run.curve, strict=True)
    axes[0].plot(done, loss, color=BLUE)
    axes[0].set(title="Mean loss of an example", ylabel="loss")
    if run.analogies:
        done, solved, within = zip(*run.analogies, strict=True)
        axes[1].plot(done, within, color=ORANGE, marker="^", label="in the first five")
        axes[1].plot(done, solved, color=BLUE, marker="o", label="solved")
        axes[1].legend(fontsize=8)
    axes[1].set(
        title="Analogies",
        ylabel="share of the questions",
        xlabel="share of the training done",
        ylim=(0, None),
    )
    axes[1].yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    axes[1].xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    _save(fig, path)


def write_plots(
    folder: Path, vectors: Vectors, run: Run | None, corpus: str
) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    written = [folder / f"{corpus}-map.svg"]
    with plt.rc_context(LOOK):
        map_chart(written[0], vectors, corpus)
        if run:
            written.append(folder / f"{corpus}-training.svg")
            curves_chart(written[1], run)
    return written
