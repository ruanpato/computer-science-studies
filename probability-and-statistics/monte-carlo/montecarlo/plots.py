"""The charts, as SVG files written at run time with matplotlib."""

import math
from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes

from montecarlo import estimate, intervals, limit, report, testing
from montecarlo.distributions import Exponential, Normal, Poisson
from montecarlo.special import normal_pdf

BLUE, ORANGE, GREEN = "#2a78d6", "#eb6834", "#1baf7a"
INK, QUIET, LIGHT = "#0b0b0b", "#52514e", "#e4e3df"


def clean(axes: Axes, title: str = "") -> None:
    axes.spines[["top", "right"]].set_visible(False)
    axes.spines[["left", "bottom"]].set_color(QUIET)
    axes.tick_params(colors=QUIET)
    axes.grid(True, color=LIGHT, linewidth=0.8)
    axes.set_axisbelow(True)
    axes.set_title(title, loc="left", fontsize="medium")


def save(figure: plt.Figure, path: Path) -> Path:
    figure.tight_layout()
    figure.savefig(path, metadata={"Date": None})
    plt.close(figure)
    return path


def distribution_chart(path: Path, seed: int) -> Path:
    """The histogram of the draws of each distribution, with its formula."""
    figure, panels = plt.subplots(1, 3, figsize=(12, 3.8))
    rng = np.random.default_rng(seed)
    for axes, one in zip(panels, (Poisson(3.2), Normal(), Exponential()), strict=True):
        draws = one.sample(20_000, rng)
        if one.discrete:
            k = np.arange(12)
            shares = [(draws == value).mean() for value in k]
            axes.bar(k, shares, color=BLUE, alpha=0.55, label="draws")
            axes.plot(k, one.pdf(k), "o", color=ORANGE, label="formula")
        else:
            spread = math.sqrt(one.variance)
            x = np.linspace(max(0, one.mean - 4 * spread), one.mean + 4 * spread, 300)
            ends = (x[0], x[-1])
            axes.hist(
                draws,
                50,
                range=ends,
                density=True,
                color=BLUE,
                alpha=0.55,
                label="draws",
            )
            axes.plot(x, one.pdf(x), color=ORANGE, linewidth=2, label="formula")
        clean(axes, report.shape(one).partition(",")[0])
    panels[0].legend(frameon=False)
    return save(figure, path)


def limit_chart(path: Path, seed: int) -> Path:
    """The means of larger and larger samples of three sources, in standard errors from the true mean."""
    sizes = (1, 5, 30, 200)
    names = ("exponential", "poisson", "raffle")
    figure, panels = plt.subplots(
        len(names), len(sizes), figsize=(12, 7.5), sharex=True
    )
    x = np.linspace(-4, 4, 200)
    for row, name in zip(panels, names, strict=True):
        one, _ = limit.source(name)
        rng = np.random.default_rng(seed)
        for axes, size in zip(row, sizes, strict=True):
            means = limit.sample_means(one, size, 20_000, rng)
            error = math.sqrt(one.variance / size)
            ends = (one.mean - 4 * error, one.mean + 4 * error)
            bars = limit.density(one, size, means, *ends, 41)
            bars = bars.in_errors(one.mean, error)
            left = bars.left + bars.width * np.arange(len(bars.heights))
            axes.bar(
                left, bars.heights, bars.width, align="edge", color=BLUE, alpha=0.55
            )
            axes.set_xlim(-4, 4)
            axes.plot(x, normal_pdf(x), color=ORANGE, linewidth=2)
            clean(axes, f"{name}, n = {size}")
    return save(figure, path)


def error_chart(path: Path, seed: int) -> Path:
    """The errors of an estimate of pi, of many runs, beside sigma / sqrt(n), and one run as it goes."""
    one = estimate.problem("pi")
    rng = np.random.default_rng(seed)
    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4.2))
    top = 100_000
    n = np.arange(1, top + 1)
    for colour in (BLUE, ORANGE, GREEN):
        left.semilogx(n, estimate.running(one, top, rng), color=colour, linewidth=1)
    band = 1.96 * one.sigma / np.sqrt(n)
    left.fill_between(
        n, one.exact - band, one.exact + band, color=LIGHT, label="95% of the runs"
    )
    left.axhline(one.exact, color=INK, linewidth=1, linestyle="--", label="pi")
    left.set(xlim=(10, top), ylim=(2, 4.2), xlabel="points", ylabel="estimate")
    left.legend(frameon=False, loc="lower right")
    clean(left, "Three runs")
    counts = [100, 300, 1000, 3000, 10_000, 30_000, 100_000]
    found = estimate.errors(one, counts, 40, rng)
    right.loglog(counts, [e.expected for e in found], "--", color=INK, label="expected")
    right.loglog(
        counts, [e.measured for e in found], "o", color=BLUE, label="40 runs, measured"
    )
    right.set(xlabel="points", ylabel="error")
    right.legend(frameon=False)
    clean(right, "The error")
    return save(figure, path)


def coverage_chart(path: Path) -> Path:
    """The exact coverage of the intervals for a proportion, for every p."""
    figure, panels = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    recipes = {"Wald": ORANGE, "Wilson": BLUE, "Clopper-Pearson": GREEN}
    ps = np.linspace(0.002, 0.5, 500)
    for axes, trials in zip(panels, (20, 100), strict=True):
        x = np.arange(trials + 1)
        logs = np.array([math.log(math.comb(trials, int(k))) for k in x])
        chances = np.exp(
            logs + x * np.log(ps)[:, None] + (trials - x) * np.log1p(-ps)[:, None]
        )
        for name, colour in recipes.items():
            lower, upper = intervals.PROPORTION_RECIPES[name](x, trials, 0.95)
            inside = (lower <= ps[:, None]) & (ps[:, None] <= upper)
            axes.plot(
                ps,
                (chances * inside).sum(axis=1),
                color=colour,
                linewidth=1.3,
                label=name,
            )
        axes.axhline(0.95, color=INK, linewidth=1, linestyle="--")
        axes.set(xlabel="true proportion", ylim=(0.5, 1.01))
        clean(axes, f"{trials} trials")
    panels[0].set_ylabel("coverage")
    panels[1].legend(frameon=False, loc="lower right")
    return save(figure, path)


def power_chart(path: Path, seed: int) -> Path:
    """The power of the t test for several sizes: lines from the integral, dots from the simulation."""
    figure, axes = plt.subplots(figsize=(8, 4.2))
    shifts = np.linspace(0, 1.5, 61)
    dots = np.linspace(0, 1.5, 11)
    rng = np.random.default_rng(seed)
    for size, colour in ((5, GREEN), (10, ORANGE), (30, BLUE)):
        line = [testing.t_power(size, float(one), 0.05) for one in shifts]
        axes.plot(shifts, line, color=colour, linewidth=1.5, label=f"n = {size}")
        found = [
            testing.rejections(Normal(), float(one), size, 0.05, 5000, rng)[2].share
            for one in dots
        ]
        axes.plot(dots, found, "o", color=colour, markersize=5)
    axes.axhline(0.05, color=INK, linewidth=1, linestyle="--")
    axes.set(
        xlabel="distance between the truth and the claim, in standard deviations",
        ylabel="share of rejections",
    )
    axes.legend(frameon=False)
    clean(axes)
    return save(figure, path)


def write_plots(folder: Path, seed: int) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    return [
        distribution_chart(folder / "distributions.svg", seed),
        limit_chart(folder / "limit.svg", seed),
        error_chart(folder / "errors.svg", seed),
        coverage_chart(folder / "coverage.svg"),
        power_chart(folder / "power.svg", seed),
    ]
