"""The charts, as SVG files written with matplotlib: the trade-off, the curves, the leaks and the intervals."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")

import matplotlib.pyplot as plt
import numpy as np

from validation import curves, intervals, leakage, tradeoff
from validation.data import ROOSTER_NOISE, clock, rooster_truth
from validation.models import Polynomial

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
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
    "svg.hashsalt": "model-validation",
    "xtick.color": MUTED,
    "ytick.color": MUTED,
}


def _save(fig, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)


def mornings_chart(path: Path, seed: int) -> None:
    """Forty fits of three degrees, on training sets that differ in their noise, with their mean and the truth."""
    x = np.linspace(-1.0, 1.0, 25)
    f = rooster_truth(x)
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, ROOSTER_NOISE, (40, len(x)))
    fine = np.linspace(-1.0, 1.0, 200)
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)
    for ax, degree, what in zip(
        axes, (1, 5, 12), ("bias", "balance", "variance"), strict=True
    ):
        fits = np.array([Polynomial(degree).fit(x, f + e).predict(fine) for e in noise])
        for i, fit in enumerate(fits):
            ax.plot(
                fine,
                fit,
                color=BLUE,
                alpha=0.18,
                linewidth=0.8,
                label="one morning's fit" if i == 0 else None,
            )
        ax.plot(fine, fits.mean(axis=0), color=ORANGE, label="mean of the 40 fits")
        ax.plot(
            fine, rooster_truth(fine), "--", color=INK, linewidth=1.3, label="truth"
        )
        ticks = np.linspace(-1.0, 1.0, 5)
        ax.set_xticks(ticks, [clock(t) for t in ticks])
        ax.set(title=f"degree {degree}: {what}", xlabel="time of the crow")
    axes[0].set(ylabel="loudness (dB)", ylim=(52, 92))
    axes[0].legend(loc="upper left", fontsize=8)
    _save(fig, path)


def tradeoff_chart(path: Path, seed: int) -> None:
    """The exact bias squared and variance and the measured error, for polynomials and for Ridge penalties."""
    x = np.linspace(-1.0, 1.0, 25)
    f = rooster_truth(x)
    degrees = list(range(3, 13))
    alphas = np.logspace(-5, 2, 15)
    panels = [
        (
            degrees,
            [lambda d=d: Polynomial(d) for d in degrees],
            "degree of the polynomial",
        ),
        (
            alphas,
            [lambda a=a: Polynomial(12, float(a)) for a in alphas],
            "Ridge penalty of a degree 12 polynomial (complexity falls to the right)",
        ),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, (values, makes, label) in zip(axes, panels, strict=True):
        parts = np.array([tradeoff.exact(make, x, f, ROOSTER_NOISE) for make in makes])
        measured = [
            tradeoff.simulate(make, x, f, ROOSTER_NOISE, 300, seed).error
            for make in makes
        ]
        noise = ROOSTER_NOISE**2
        ax.plot(values, parts[:, 0], color=BLUE, marker="o", label="bias squared")
        ax.plot(values, parts[:, 1], color=ORANGE, marker="s", label="variance")
        ax.plot(
            values,
            parts.sum(axis=1) + noise,
            color=AQUA,
            marker="^",
            label="bias squared + variance + noise",
        )
        ax.scatter(
            values, measured, color=INK, s=14, zorder=4, label="measured on new crows"
        )
        ax.axhline(noise, color=MUTED, linewidth=1.0, linestyle=":")
        ax.annotate(
            "noise",
            (0.99, noise),
            xycoords=("axes fraction", "data"),
            xytext=(0, 3),
            textcoords="offset points",
            ha="right",
            color=MUTED,
        )
        ax.set(xlabel=label, ylim=(0, 20))
    axes[1].set_xscale("log")
    axes[0].set(ylabel="squared error (dB$^2$)", title="More terms, more variance")
    axes[1].set(title="A stronger penalty trades variance for bias")
    axes[0].legend(loc="upper left", fontsize=8)
    _save(fig, path)


def _draw_curve(ax, shown: curves.Shown) -> None:
    for values, colour, marker, name in (
        (shown.curve.train, BLUE, "o", "training"),
        (shown.curve.validation, ORANGE, "s", "validation"),
    ):
        mean, spread = values.mean(axis=1), values.std(axis=1, ddof=1)
        at = shown.curve.values
        if shown.metric.greater_is_better:
            ax.fill_between(at, mean - spread, mean + spread, color=colour, alpha=0.12)
        ax.plot(at, mean, color=colour, marker=marker, label=name)
    ax.set(title=shown.title, xlabel=shown.setting)


def learning_chart(path: Path, seed: int) -> None:
    """Learning curves of a line, a polynomial of degree 9 and the logistic regression of the case study."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, degree in zip(axes, (1, 9), strict=False):
        _draw_curve(ax, curves.learning("rooster", degree, seed))
        ax.axhline(
            ROOSTER_NOISE**2, color=MUTED, linewidth=1.0, linestyle=":", label="noise"
        )
        ax.set(yscale="log", ylim=(1, 2e3), ylabel="squared error (dB$^2$), log scale")
        ax.legend(fontsize=8)
    _draw_curve(axes[2], curves.learning("breast-cancer", 1.0, seed))
    axes[2].set(ylabel="accuracy (band: one deviation of the folds)")
    axes[2].legend(loc="lower right", fontsize=8)
    _save(fig, path)


def validation_chart(path: Path, seed: int) -> None:
    """Validation curves of the degree, beside the true risk, and of C in logistic regression."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    rooster = curves.validation("rooster", seed)
    _draw_curve(axes[0], rooster)
    axes[0].plot(
        rooster.curve.values,
        rooster.truth,
        color=AQUA,
        marker="^",
        label="true risk on new crows",
    )
    axes[0].set(yscale="log", ylabel="squared error (dB$^2$), log scale")
    _draw_curve(axes[1], curves.validation("breast-cancer", seed))
    axes[1].set(
        xscale="log",
        xlabel="C (a weaker penalty to the right)",
        ylabel="accuracy (band: one deviation of the folds)",
    )
    axes[0].legend(loc="upper left", fontsize=8)
    axes[1].legend(loc="lower right", fontsize=8)
    _save(fig, path)


def leakage_chart(path: Path, seed: int) -> None:
    """Each simulated contest as a point: what a wrong and a right protocol say about omens worth nothing."""
    leak = leakage.selection_leak()
    flattery = leakage.winners_flattery()
    rows = [
        ("omens chosen on all bakers", leak.outside, ORANGE),
        ("omens chosen inside each fold", leak.inside, BLUE),
        ("the same model on new bakers", leak.new, BLUE),
        ("best score of 50 models", flattery.best, ORANGE),
        ("nested score of that search", flattery.nested, BLUE),
    ]
    rng = np.random.default_rng(seed)
    fig, ax = plt.subplots(figsize=(8, 3.8))
    for i, (_, values, colour) in enumerate(rows):
        ax.scatter(
            values,
            i + rng.uniform(-0.16, 0.16, len(values)),
            s=22,
            color=colour,
            alpha=0.6,
            linewidths=0,
        )
        ax.plot([values.mean()] * 2, [i - 0.32, i + 0.32], color=INK, linewidth=2)
        ax.annotate(
            f"{values.mean():.2f}",
            (values.mean(), i - 0.34),
            ha="center",
            va="bottom",
            color=INK,
        )
    ax.axvline(0.5, color=MUTED, linewidth=1.0, linestyle=":")
    ax.set_yticks(range(len(rows)), [name for name, _, _ in rows])
    ax.invert_yaxis()
    ax.set(
        xlim=(0.25, 1.02),
        ylim=(len(rows) - 0.4, -0.75),
        xlabel="accuracy (the truth is 0.5); one point per contest, the mean as a line",
        title="Orange: protocols that leak. Blue: protocols that do not",
    )
    ax.grid(axis="y", visible=False)
    _save(fig, path)


def interval_chart(path: Path, seed: int) -> None:
    """Sixty bootstrap intervals, each minus the true accuracy of its model: those that miss 0 are orange."""
    result = intervals.coverage(simulations=60)
    order = np.argsort(result.estimate - result.truth)
    low = (result.bootstrap[:, 0] - result.truth)[order]
    high = (result.bootstrap[:, 1] - result.truth)[order]
    middle = (result.estimate - result.truth)[order]
    misses = (low > 0) | (high < 0)
    fig, ax = plt.subplots(figsize=(8, 4))
    at = np.arange(len(order))
    for chosen, colour, name in (
        (~misses, BLUE, "holds the true accuracy"),
        (misses, ORANGE, "misses it"),
    ):
        ax.vlines(at[chosen], low[chosen], high[chosen], color=colour, linewidth=2)
        ax.scatter(
            at[chosen],
            middle[chosen],
            color=colour,
            s=16,
            label=f"{name} ({chosen.sum()})",
        )
    ax.axhline(0.0, color=INK, linewidth=1.0)
    ax.set(
        xlabel="simulated batches of 120 loaves, sorted",
        ylabel="cross-validation score minus true accuracy",
        title="95% bootstrap intervals of a 10-fold score",
    )
    ax.legend(loc="upper left", fontsize=8)
    ax.grid(axis="x", visible=False)
    _save(fig, path)


CHARTS = {
    "mornings.svg": mornings_chart,
    "tradeoff.svg": tradeoff_chart,
    "learning-curves.svg": learning_chart,
    "validation-curves.svg": validation_chart,
    "leakage.svg": leakage_chart,
    "intervals.svg": interval_chart,
}


def write_plots(out: str, seed: int) -> list[Path]:
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    with plt.rc_context(LOOK):
        for name, draw in CHARTS.items():
            draw(folder / name, seed)
    return [folder / name for name in CHARTS]
