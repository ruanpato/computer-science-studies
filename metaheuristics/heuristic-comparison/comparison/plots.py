"""The charts, as SVG files written at run time with matplotlib."""

import math
from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

from comparison.analysis import analyse
from comparison.experiment import Experiment
from comparison.friedman import critical_difference
from comparison.report import LEAST_GAP, band

BLUE, INK, QUIET, LIGHT = "#2a78d6", "#0b0b0b", "#52514e", "#e4e3df"
SURFACE = "#fcfcfb"


def clean(axes: Axes, title: str = "") -> None:
    axes.spines[["top", "right"]].set_visible(False)
    axes.spines[["left", "bottom"]].set_color(QUIET)
    axes.tick_params(colors=QUIET, labelsize="small")
    axes.set_axisbelow(True)
    axes.set_title(title, loc="left", fontsize="medium", color=INK)


def gap_axis(axis) -> None:
    """A logarithmic axis of per cents."""
    axis.axes.set(**{f"{axis.axis_name}scale": "log"})
    axis.set_major_locator(FixedLocator([0.1, 1, 10, 100, 1000]))
    axis.set_minor_locator(NullLocator())
    axis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}%"))


def save(figure: plt.Figure, path: Path) -> Path:
    figure.patch.set_facecolor(SURFACE)
    figure.savefig(path, metadata={"Date": None})
    plt.close(figure)
    return path


def above(cost: float, bound: int) -> float:
    """The gap in per cent, or no number while there is no tour."""
    return max(LEAST_GAP, 100 * (cost / bound - 1)) if cost < math.inf else math.nan


def curves_chart(experiment: Experiment, instance: str, path: Path) -> Path:
    """One panel for each technique: the median of its runs with two bands, and the medians of the others."""
    plan = experiment.plan
    bound = next(one.bound for one in experiment.instances if one.name == instance)
    budget = [100 * (part + 1) / plan.parts for part in range(plan.parts)]
    bands = {
        who: [
            [above(cost, bound) for cost in line]
            for line in zip(
                *(band(experiment, instance, who, part) for part in range(plan.parts)),
                strict=True,
            )
        ]
        for who in plan.techniques
    }
    figure, panels = plt.subplots(
        2, 4, figsize=(12, 6), sharex=True, sharey=True, layout="constrained"
    )
    for axes, who in zip(panels.flat, plan.techniques, strict=True):
        for other in plan.techniques:
            if other != who:
                axes.plot(budget, bands[other][2], color=LIGHT, linewidth=1.2)
        least, first, middle, third, most = bands[who]
        axes.fill_between(budget, least, most, color=BLUE, alpha=0.18, linewidth=0)
        axes.fill_between(budget, first, third, color=BLUE, alpha=0.35, linewidth=0)
        axes.plot(budget, middle, color=BLUE, linewidth=2)
        gap_axis(axes.yaxis)
        axes.set(ylim=(LEAST_GAP * 0.8, 2000), xlim=(0, 100))
        axes.xaxis.set_major_locator(FixedLocator([0, 25, 50, 75, 100]))
        axes.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}%"))
        clean(axes, who)
        axes.annotate(
            f"{middle[-1]:,.1f}%",
            (100, middle[-1]),
            (-4, 7),
            textcoords="offset points",
            ha="right",
            fontsize="small",
            color=INK,
        )
    figure.supxlabel("part of the budget", fontsize="medium", color=QUIET)
    figure.supylabel("above the lower bound", fontsize="medium", color=QUIET)
    figure.suptitle(
        f"{instance}: the median of {plan.runs} runs, the middle half and all of them; "
        "in grey, the medians of the other techniques",
        fontsize="medium",
        color=INK,
        x=0.01,
        ha="left",
    )
    return save(figure, path)


def draw_boxes(axes: Axes, values: list[list[float]], names: list[str]) -> None:
    """Horizontal boxes with their whiskers at the least and the most, and every value as a dot."""
    drawn = [[max(value, LEAST_GAP) for value in one] for one in values]
    axes.boxplot(
        drawn,
        orientation="horizontal",
        whis=(0, 100),
        widths=0.55,
        patch_artist=True,
        boxprops={"facecolor": "#cde2fb", "edgecolor": BLUE},
        medianprops={"color": INK, "linewidth": 2},
        whiskerprops={"color": BLUE},
        capprops={"color": BLUE},
    )
    for row, one in enumerate(drawn, start=1):
        axes.plot(one, [row] * len(one), "o", color=BLUE, markersize=2.5, alpha=0.5)
    axes.set_yticks(range(1, len(names) + 1), names)
    axes.invert_yaxis()
    axes.set_xlim(LEAST_GAP * 0.8, 3000)
    gap_axis(axes.xaxis)
    axes.grid(True, axis="x", color=LIGHT, linewidth=0.8)


def medians_chart(experiment: Experiment, path: Path) -> Path:
    """One box for each technique, over the medians of every instance."""
    order = list(analyse(experiment).techniques)
    figure, axes = plt.subplots(figsize=(9, 4.5), layout="constrained")
    draw_boxes(axes, [experiment.gaps(who) for who in order], order)
    clean(
        axes,
        f"How far the median run is above the lower bound, on {len(experiment.instances)} instances",
    )
    return save(figure, path)


def runs_chart(experiment: Experiment, path: Path) -> Path:
    """One panel for each instance, with one box for the runs of each technique."""
    order = list(analyse(experiment).techniques)
    figure, panels = plt.subplots(
        6, 4, figsize=(13, 16), sharex=True, sharey=True, layout="constrained"
    )
    ordered = sorted(experiment.instances, key=lambda one: (one.kind, one.cities))
    halves = len(ordered) // 2
    for place, one in enumerate(ordered):
        row, column = divmod(place % halves, 2)
        axes = panels[row][column + 2 * (place // halves)]
        values = [
            [100 * (cost / one.bound - 1) for cost in experiment.costs[one.name, who]]
            for who in order
        ]
        axes.yaxis.set_inverted(False)
        draw_boxes(axes, values, order)
        clean(axes, one.name)
    figure.supxlabel(
        f"above the lower bound, {experiment.plan.runs} runs",
        fontsize="medium",
        color=QUIET,
    )
    return save(figure, path)


def ranks_chart(experiment: Experiment, path: Path) -> Path:
    """The critical-difference diagram: the mean ranks, and lines over those that each test does not separate."""
    found = analyse(experiment)
    order, ranks = found.techniques, found.mean_ranks
    last = len(order)
    apart = critical_difference(last, found.friedman.blocks, found.level)
    figure, axes = plt.subplots(figsize=(9, 4.2), layout="constrained")
    axes.set(xlim=(0.2, last + 0.8), ylim=(-last / 2 - 0.8, 3.4))
    axes.axis("off")
    axes.plot([1, last], [0, 0], color=INK, linewidth=1.2)
    for rank in range(1, last + 1):
        axes.plot([rank, rank], [0, 0.14], color=INK, linewidth=1.2)
        axes.text(rank, 0.25, str(rank), ha="center", color=QUIET, fontsize="small")
    half = (last + 1) // 2
    for place, who in enumerate(order):
        left = place < half
        level = -(place if left else last - 1 - place) - 0.9
        side = 0.95 if left else last + 0.05
        axes.plot(
            [ranks[who], ranks[who], side], [0, level, level], color=QUIET, linewidth=1
        )
        axes.plot(ranks[who], 0, "o", color=BLUE, markersize=8, zorder=3)
        axes.text(
            side + (-0.06 if left else 0.06),
            level,
            f"{who}  {ranks[who]:.2f}" if left else f"{ranks[who]:.2f}  {who}",
            ha="right" if left else "left",
            va="center",
            color=INK,
            fontsize="small",
        )
    height = 0.95
    for group in found.groups(apart):
        ends = [ranks[group[0]] - 0.06, ranks[group[-1]] + 0.06]
        axes.plot(ends, [height] * 2, color=BLUE, linewidth=4, solid_capstyle="butt")
        height += 0.3
    axes.plot([1, 1 + apart], [height + 0.2] * 2, color=INK, linewidth=1.5, marker="|")
    axes.text(
        1 + apart + 0.12,
        height + 0.2,
        f"critical difference of Nemenyi, {apart:.2f}; the lines join what it does not separate",
        va="center",
        color=QUIET,
        fontsize="small",
    )
    planned = found.groups()
    words = "; ".join(", ".join(group) for group in planned) if planned else "none"
    axes.set_title(
        f"Mean ranks on {found.friedman.blocks} instances. "
        f"Groups that Wilcoxon's test with Holm's correction does not separate: {words}",
        loc="left",
        fontsize="medium",
        color=INK,
    )
    return save(figure, path)


def write_plots(experiment: Experiment, folder: Path) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    # Fixed names inside the SVG, so that the same data give the same file.
    matplotlib.rcParams["svg.hashsalt"] = "heuristic-comparison"
    return [
        *(
            curves_chart(experiment, name, folder / f"curves-{name}.svg")
            for name in experiment.plan.curves
        ),
        medians_chart(experiment, folder / "medians.svg"),
        runs_chart(experiment, folder / "runs.svg"),
        ranks_chart(experiment, folder / "ranks.svg"),
    ]
