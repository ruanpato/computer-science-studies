"""The charts, as SVG files written with matplotlib: impurities, decision boundaries, k, out-of-bag error and
importances."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Circle

from trees import experiments
from trees.data import ROPE, SIDE, STAKE, load, pasture, pasture_grid, reached
from trees.impurity import entropy, error_rate, gini

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
PALE_BLUE, PALE_ORANGE = "#cde2fb", "#fbd9c9"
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
    "svg.hashsalt": "trees-and-forests",
    "xtick.color": MUTED,
    "ytick.color": MUTED,
}


def _save(fig, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)


def impurity_chart(path: Path, seed: int) -> None:
    """The three impurities of a group with two classes, against the share of one of them."""
    share = np.linspace(0.0, 1.0, 201)
    counts = np.column_stack([share, 1.0 - share])
    fig, ax = plt.subplots(figsize=(6.5, 4))
    for values, colour, name in (
        (entropy(counts), BLUE, "entropy (bits)"),
        (gini(counts), ORANGE, "Gini"),
        (error_rate(counts), AQUA, "error rate"),
    ):
        ax.plot(share, values, color=colour, label=name)
    ax.set(
        xlabel="share of the first class",
        ylabel="impurity",
        title="Entropy and Gini bend; the error rate has straight sides",
    )
    ax.legend(loc="upper left", fontsize=8)
    _save(fig, path)


PANELS = {
    "1-nn": "1 neighbour",
    "15-nn": "15 neighbours",
    "stump": "a tree of one question",
    "small-tree": "tree, depth 5, leaves of 5",
    "full-tree": "tree without limits",
    "forest": "forest of 100 trees",
}


def boundary_chart(path: Path, seed: int) -> None:
    """What six models say of every point of the pasture, with the hats they learned from and the rope."""
    hats = pasture()
    side = 150
    fine = pasture_grid(side, side)
    truth = reached(fine)
    x = fine[:side, 0]
    y = fine[::side, 1]
    fig, axes = plt.subplots(2, 3, figsize=(11, 7.6), sharex=True, sharey=True)
    for ax, (name, title) in zip(axes.flat, PANELS.items(), strict=True):
        model = experiments.MAP_MODELS[name]().fit(hats.X, hats.y)
        says = model.predict(fine)
        ax.contourf(
            x,
            y,
            says.reshape(side, side),
            levels=[-0.5, 0.5, 1.5],
            cmap=ListedColormap([PALE_BLUE, PALE_ORANGE]),
        )
        for label, colour, marker, word in (
            (0, BLUE, "o", "ignored"),
            (1, ORANGE, "^", "eaten"),
        ):
            at = hats.X[hats.y == label]
            ax.scatter(
                *at.T, s=13, color=colour, marker=marker, linewidths=0, label=word
            )
        ax.add_patch(
            Circle(STAKE, ROPE, fill=False, color=INK, linestyle="--", linewidth=1.2)
        )
        ax.set(
            title=f"{title}: {np.mean(says == truth):.1%} of the area",
            xlim=(0, SIDE),
            ylim=(0, SIDE),
            aspect="equal",
        )
        ax.grid(visible=False)
    for ax in axes[1]:
        ax.set(xlabel="metres from the gate")
    for ax in axes[:, 0]:
        ax.set(ylabel="metres from the pond")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(
        handles, labels, loc="upper right", ncols=2, fontsize=8, bbox_to_anchor=(1, 1)
    )
    fig.suptitle(
        "Where each model expects a hat to be eaten, and how much of the area it gets right "
        "(dashed: the rope)",
        x=0.01,
        ha="left",
        fontsize=10,
    )
    _save(fig, path)


def neighbours_chart(path: Path, seed: int) -> None:
    """The accuracy of k-NN against k, on the samples it keeps and on the folds held out."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, name in zip(axes, ("pasture", "breast-cancer"), strict=True):
        rows = experiments.neighbours_table(load(name), seed=seed)
        ks = [row.k for row in rows]
        for values, colour, marker, label in (
            ([r.train for r in rows], BLUE, "o", "training samples"),
            ([r.euclidean for r in rows], ORANGE, "s", "folds held out"),
        ):
            ax.plot(ks, values, color=colour, marker=marker, label=label)
        ax.set(title=name, xlabel="k (simpler to the right)", xscale="log")
        ax.set_xticks(ks, [str(k) for k in ks])
        ax.minorticks_off()
    axes[0].set(ylabel="accuracy")
    axes[0].legend(loc="upper right", fontsize=8)
    _save(fig, path)


def oob_chart(path: Path, seed: int) -> None:
    """The error of a forest as it grows, by three estimates."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, name in zip(axes, ("pasture", "breast-cancer"), strict=True):
        found = experiments.out_of_bag(load(name), 100, seed)
        trees = np.arange(1, len(found.oob) + 1)
        for values, colour, label in (
            (found.oob, BLUE, "out of bag"),
            (found.folds, ORANGE, "5 folds"),
            (found.test, AQUA, "test part"),
        ):
            ax.plot(trees, values, color=colour, linewidth=1.6, label=label)
        ax.set(title=name, xlabel="trees in the forest", ylim=(0, None))
    axes[0].set(ylabel="share of mistakes")
    axes[0].legend(loc="lower right", fontsize=8)
    _save(fig, path)


def importance_chart(path: Path, seed: int) -> None:
    """The two importances of the wardrobe side by side: the useless columns are the last three."""
    found = experiments.importances(load("wardrobe"), seed=seed)
    at = np.arange(len(found.names))
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    useful = np.array([BLUE] * 3 + [ORANGE] * 3)
    axes[0].barh(at, found.impurity, color=useful, height=0.62)
    axes[0].set(title="By impurity, while growing", xlabel="share of the decrease")
    axes[1].barh(
        at,
        found.test.mean,
        xerr=found.test.spread,
        color=useful,
        height=0.62,
        error_kw={"ecolor": MUTED, "elinewidth": 1},
    )
    axes[1].axvline(0.0, color=INK, linewidth=1.0)
    axes[1].set(
        title="By permutation, on the test part", xlabel="accuracy lost when shuffled"
    )
    axes[0].set_yticks(at, found.names)
    axes[0].invert_yaxis()
    for ax in axes:
        ax.grid(axis="y", visible=False)
    fig.suptitle(
        "Blue: columns about the place. Orange: columns that say nothing",
        x=0.01,
        ha="left",
        fontsize=10,
    )
    _save(fig, path)


CHARTS = {
    "impurity.svg": impurity_chart,
    "boundaries.svg": boundary_chart,
    "neighbours.svg": neighbours_chart,
    "out-of-bag.svg": oob_chart,
    "importance.svg": importance_chart,
}


def write_plots(out: str, seed: int) -> list[Path]:
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    with plt.rc_context(LOOK):
        for name, draw in CHARTS.items():
            draw(folder / name, seed)
    return [folder / name for name in CHARTS]
