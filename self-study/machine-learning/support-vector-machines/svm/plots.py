"""The charts, as SVG files written with matplotlib: the losses, the road for three values of C, the kernels on the
pond, the grid of C and gamma, and the gap of the descent."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle

from svm import experiments
from svm.data import LEVEL, LINE, POND, RADIUS, load
from svm.machine import KernelSVM
from svm.objective import hinge

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
PALE = ["#cde2fb", "#eef4fc", "#fdf0ea", "#fbd9c9"]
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
    "svg.hashsalt": "support-vector-machines",
    "xtick.color": MUTED,
    "ytick.color": MUTED,
}


def _save(fig, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)


def loss_chart(path: Path) -> None:
    """The hinge beside the mistake it stands for and the loss of the logistic regression."""
    m = np.linspace(-2.5, 3.0, 221)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.step([-2.5, 0, 3], [1, 1, 0], color=MUTED, linewidth=1.5, label="a mistake")
    ax.plot(m, hinge(m), color=BLUE, label="hinge")
    ax.plot(m, hinge(m) ** 2, color=AQUA, linestyle="-.", label="hinge, squared")
    ax.plot(m, np.logaddexp(0, -m), color=ORANGE, linestyle="--", label="log loss")
    ax.set(
        xlabel="margin y f(x): right to the right of 0",
        ylabel="loss",
        ylim=(0, 4),
        title="The hinge forgets a sample from the margin 1 on",
    )
    ax.legend(loc="upper right")
    _save(fig, path)


def _plane(ax, model: KernelSVM, data) -> None:
    """The sides, the edges of the road, the samples, and a ring around each support vector."""
    x = np.linspace(-13.6, 13.6, 180)
    y = np.linspace(-9.4, 9.4, 124)
    points = np.column_stack([np.tile(x, len(y)), np.repeat(y, len(x))])
    # Rounded, so that a w of 0 but for rounding errors draws no edge.
    f = np.round(model.decision_function(points), 4).reshape(len(y), len(x))
    ax.contourf(x, y, f, levels=[-1e9, -1, 0, 1, 1e9], colors=PALE)
    if f.min() < -1 and f.max() > 1:
        ax.contour(
            x,
            y,
            f,
            [-1, 0, 1],
            colors=INK,
            linewidths=[0.8, 2, 0.8],
            linestyles="solid",
        )
    elif f.min() < 0 < f.max():
        ax.contour(x, y, f, [0], colors=INK, linewidths=2)
    for label, colour, marker, word in (
        (0, BLUE, "o", "goose"),
        (1, ORANGE, "^", "tomato plant"),
    ):
        at = data.X[data.y == label]
        ax.scatter(*at.T, s=12, color=colour, marker=marker, linewidths=0, label=word)
    ax.scatter(
        *model.support_vectors_.T,
        s=42,
        facecolors="none",
        edgecolors=INK,
        linewidths=0.8,
        label="support vector",
    )
    ax.set(xlim=(x[0], x[-1]), ylim=(y[0], y[-1]), aspect="equal")
    ax.grid(visible=False)


def _legend(fig, ax) -> None:
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper right", ncols=3, fontsize=8)


def road_chart(path: Path) -> None:
    """The same windy morning with three prices for a sample on the road, and the line of the surveyor."""
    data = load("windy")
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.7), sharey=True)
    for ax, C in zip(axes, (0.001, 0.01, 1.0), strict=True):
        model = KernelSVM(C, "linear").fit(data.X, data.y)
        _plane(ax, model, data)
        start = LEVEL * LINE
        along = np.array([-LINE[1], LINE[0]])
        ax.axline(start, start + along, color=MUTED, linestyle=":", linewidth=1.5)
        ax.set(
            title=f"C = {C:g}: {2 * model.half_width_:.1f} m wide, {len(model.support_)} support vectors",
            xlabel="metres east of the well",
        )
    axes[0].set(ylabel="metres north of the well")
    _legend(fig, axes[0])
    fig.suptitle(
        "A smaller price makes a wider road (dotted: the line of the surveyor, before the wind)",
        x=0.01,
        ha="left",
        fontsize=10,
    )
    _save(fig, path)


def kernel_chart(path: Path) -> None:
    """The pond with four kernels, beside the edge of the water."""
    data = load("pond")
    judged = experiments.parts(data)
    fig, axes = plt.subplots(2, 2, figsize=(10, 7.6), sharex=True, sharey=True)
    for ax, (name, options) in zip(axes.flat, experiments.KERNELS.items(), strict=True):
        model = KernelSVM(1.0, **options).fit(data.X, data.y)
        _plane(ax, model, data)
        ax.add_patch(
            Circle(POND, RADIUS, fill=False, color=MUTED, linestyle=":", linewidth=1.5)
        )
        new = np.mean(model.predict(judged.X_new) == judged.y_new)
        ax.set(title=f"{name}: right on {new:.1%} of 4,000 new samples")
    for ax in axes[1]:
        ax.set(xlabel="metres east of the well")
    for ax in axes[:, 0]:
        ax.set(ylabel="metres north of the well")
    _legend(fig, axes[0, 0])
    fig.suptitle(
        "Geese in a round pond, C = 1 (dotted: the edge of the water)",
        x=0.01,
        ha="left",
        fontsize=10,
    )
    _save(fig, path)


def grid_chart(path: Path) -> None:
    """The two ditches with nine pairs of C and gamma."""
    data = load("ditches")
    judged = experiments.parts(data)
    fig, axes = plt.subplots(3, 3, figsize=(12, 9.4), sharex=True, sharey=True)
    for line, gamma in zip(axes, (0.01, 0.1, 3.0), strict=True):
        for ax, C in zip(line, (0.1, 1.0, 100.0), strict=True):
            model = KernelSVM(C, "rbf", gamma=gamma).fit(data.X, data.y)
            _plane(ax, model, data)
            new = np.mean(model.predict(judged.X_new) == judged.y_new)
            ax.set(
                title=f"C = {C:g}, gamma = {gamma:g}: {new:.1%}, {len(model.support_)} vectors"
            )
    _legend(fig, axes[0, 0])
    fig.suptitle(
        "Two ditches, RBF kernel, and the share of 4,000 new samples each machine gets right",
        x=0.01,
        ha="left",
        fontsize=10,
    )
    _save(fig, path)


def race_chart(path: Path) -> None:
    """The best primal and the best dual value of the descent, and the gap between them."""
    found = experiments.race(experiments.parts(load("windy")), 1.0)
    steps = np.arange(1, len(found.history) + 1)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].plot(steps, found.history[:, 0], color=BLUE, label="primal, best so far")
    axes[0].plot(
        steps,
        found.history[:, 1],
        color=ORANGE,
        linestyle="--",
        label="dual, best so far",
    )
    axes[0].axhline(found.best, color=INK, linewidth=0.8)
    axes[0].set(
        xscale="log",
        ylim=(0, 3 * found.best),
        xlabel="steps of the descent",
        title="The two values meet at the answer",
    )
    axes[0].legend(loc="upper right", fontsize=8)
    gap = (found.history[:, 0] - found.history[:, 1]) / found.best
    axes[1].plot(steps, gap, color=BLUE, label="gap / value")
    axes[1].plot(
        steps,
        gap[99] * 100 / steps,
        color=MUTED,
        linestyle=":",
        linewidth=1.2,
        label="a line that falls as 1 / steps",
    )
    axes[1].set(
        xscale="log",
        yscale="log",
        xlabel="steps of the descent",
        title="How far the answer can be from the best one",
    )
    axes[1].legend(loc="upper right", fontsize=8)
    _save(fig, path)


CHARTS = {
    "losses.svg": loss_chart,
    "road.svg": road_chart,
    "kernels.svg": kernel_chart,
    "grid.svg": grid_chart,
    "race.svg": race_chart,
}


def write_plots(out: str) -> list[Path]:
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    with plt.rc_context(LOOK):
        for name, draw in CHARTS.items():
            draw(folder / name)
    return [folder / name for name in CHARTS]
