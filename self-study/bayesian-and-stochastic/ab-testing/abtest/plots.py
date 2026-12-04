"""The charts, as SVG files written at run time with matplotlib."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes

from abtest import looks, report
from abtest.analysis import analyse
from abtest.counts import CASES
from abtest.looks import RULES, Plan, label
from beta_binomial.beta import Beta

BLUE, ORANGE, GREEN = "#2a78d6", "#eb6834", "#1baf7a"
INK, QUIET, LIGHT = "#0b0b0b", "#52514e", "#e4e3df"
COLOURS = dict(zip(RULES, (ORANGE, BLUE, GREEN), strict=True))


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


def posterior_chart(path: Path) -> Path:
    """The two posteriors of each case, over the observed rates."""
    figure, panels = plt.subplots(1, len(CASES), figsize=(13, 3.6))
    for axes, case in zip(panels, CASES.values(), strict=True):
        one = analyse(*case.counts)
        ends = [
            value
            for after in one.posteriors
            for value in (after.ppf(0.0005), after.ppf(0.9995))
        ]
        x = np.linspace(min(ends), max(ends), 400)
        for name, after, seen, colour in zip(
            "AB", one.posteriors, case.counts, (ORANGE, BLUE), strict=True
        ):
            y = [after.pdf(float(value)) for value in x]
            axes.plot(x, y, color=colour, linewidth=2, label=f"{name}: {seen}")
            axes.fill_between(x, y, color=colour, alpha=0.2)
            axes.plot([seen.rate], [0], "^", color=colour, clip_on=False, zorder=3)
        axes.set(xlabel="rate", ylim=(0, None), yticks=[])
        axes.margins(y=0.3)
        axes.set_ylim(0, axes.get_ylim()[1] * 1.15)
        axes.legend(frameon=False, loc="upper right", fontsize="small")
        clean(axes, f"{case.name}: P(B > A) = {report.chance(one.better)}")
    return save(figure, path)


def difference_chart(path: Path) -> Path:
    """The posterior of B - A, the side where B is better, and the two intervals."""
    figure, panels = plt.subplots(1, len(CASES), figsize=(13, 3.8))
    for axes, case in zip(panels, CASES.values(), strict=True):
        one = analyse(*case.counts)
        gap = one.difference()
        low = max(min(gap.mean - 4 * gap.sd, -gap.sd), -1)
        high = min(max(gap.mean + 4 * gap.sd, gap.sd), 1)
        x = np.linspace(low, high, 401)
        y = gap.pdf(x)
        axes.plot(x, y, color=INK, linewidth=1.5)
        axes.fill_between(
            x, y, where=x >= 0, color=BLUE, alpha=0.35, label="B is better"
        )
        axes.fill_between(
            x, y, where=x <= 0, color=ORANGE, alpha=0.35, label="A is better"
        )
        axes.axvline(0, color=INK, linewidth=1, linestyle="--")
        top = y.max()
        for height, ends, colour, name in (
            (-0.10, one.credible(), BLUE, "credible"),
            (-0.20, one.confidence(), QUIET, "confidence"),
        ):
            axes.plot(
                ends,
                [height * top] * 2,
                color=colour,
                linewidth=4,
                solid_capstyle="butt",
                label=f"95% {name}",
            )
        axes.set(xlabel="B - A", yticks=[], ylim=(-0.28 * top, 1.1 * top))
        clean(axes, f"{case.name}: p = {report.chance(one.test.p_value)}")
    handles, names = panels[0].get_legend_handles_labels()
    figure.legend(
        handles,
        names,
        frameon=False,
        ncols=4,
        loc="upper center",
        bbox_to_anchor=(0.5, 0),
    )
    figure.tight_layout()
    figure.savefig(path, metadata={"Date": None}, bbox_inches="tight")
    plt.close(figure)
    return path


def looks_chart(path: Path, seed: int) -> Path:
    """Two equal variants: P(B > A) in some runs, and the share of the runs with a declared winner up to each look."""
    plan, rate, runs = Plan(), 0.12, 20_000
    rng = np.random.default_rng(seed)
    seen = looks.tables(plan)
    people = plan.sizes()
    figure, (left, right) = plt.subplots(1, 2, figsize=(12, 4.4))
    groups = rng.binomial(plan.step, rate, (2, 30, plan.looks)).cumsum(axis=2)
    paths = np.array(
        [one.better[groups[0, :, k], groups[1, :, k]] for k, one in enumerate(seen)]
    )
    outside = np.maximum(paths, 1 - paths) >= plan.sure
    for k in np.argsort(outside.any(axis=0)):
        stops = outside[:, k].any()
        left.plot(
            people,
            paths[:, k],
            color=BLUE if stops else QUIET,
            alpha=0.9 if stops else 0.3,
            linewidth=1,
        )
        if stops:
            first = int(np.argmax(outside[:, k]))
            left.plot(people[first], paths[first, k], "o", color=BLUE, markersize=5)
    for height in (plan.sure, 1 - plan.sure):
        left.axhline(height, color=INK, linewidth=1, linestyle="--")
    left.set(xlabel="people in each variant", ylabel="P(B > A)", ylim=(0, 1))
    clean(left, f"30 runs with equal rates: {outside.any(axis=0).sum()} cross a line")

    exact = looks.exact_equal(plan, rate)
    found = looks.simulate(plan, looks.equal_rates(rate, runs), rng, seen)
    for name, colour in COLOURS.items():
        right.plot(
            people, exact[name], color=colour, linewidth=1.5, label=label(name, plan)
        )
        right.plot(people, found[name].by_look(), "o", color=colour, markersize=4)
    right.axhline(plan.alpha, color=INK, linewidth=1, linestyle="--")
    right.set(
        xlabel="people in each variant", ylabel="declared a winner", ylim=(0, 1.02)
    )
    right.legend(frameon=False, loc="center right", bbox_to_anchor=(1, 0.5))
    clean(right, f"Equal rates of {rate:g}: exact (lines), {runs:,} runs (dots)")
    return save(figure, path)


def calibration_chart(path: Path, seed: int) -> Path:
    """When a run stops and claims a probability, how often is the choice the better one?"""
    plan, runs = Plan(), 60_000
    figure, panels = plt.subplots(1, len(report.WORLDS), figsize=(13, 4.2), sharey=True)
    edges = np.array([0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.975, 1.0])
    rng = np.random.default_rng(seed)
    for axes, (world, prior) in zip(panels, report.WORLDS.values(), strict=True):
        one = report.world_runs(plan, world, prior, runs, rng)["loss"]
        claimed, right = one.claimed[one.declared], one.right[one.declared]
        bins = np.clip(
            np.searchsorted(edges, claimed, side="right") - 1, 0, len(edges) - 2
        )
        points = [
            (claimed[bins == k].mean(), right[bins == k].mean(), (bins == k).sum())
            for k in range(len(edges) - 1)
            if (bins == k).sum() >= 100
        ]
        x, y, counts = map(np.array, zip(*points, strict=True))
        axes.plot([0.5, 1], [0.5, 1], color=INK, linewidth=1, linestyle="--")
        axes.errorbar(
            x,
            y,
            yerr=2 * np.sqrt(y * (1 - y) / counts),
            fmt="o-",
            color=GREEN,
            linewidth=1.2,
        )
        axes.set(xlabel="claimed at the stop", xlim=(0.48, 1.02), ylim=(0.48, 1.02))
        clean(axes, f"rates {report.named(world)}, prior {report.named(prior)}")
    panels[0].set_ylabel("the choice was right")
    return save(figure, path)


def prior_chart(path: Path) -> Path:
    """P(B > A) and the expected loss of B as the prior, always with mean 0.12, is worth more and more people."""
    worth = np.geomspace(1, 100_000, 41)
    figure, (left, right) = plt.subplots(1, 2, figsize=(11, 4))
    for name, colour in (("ferry", BLUE), ("choir", ORANGE), ("bell", GREEN)):
        found = [
            analyse(*CASES[name].counts, Plan(prior=Beta(0.12 * w, 0.88 * w)))
            for w in worth
        ]
        sure = [max(one.better, 1 - one.better) for one in found]
        left.semilogx(worth, sure, color=colour, linewidth=2, label=name)
        right.loglog(
            worth, [min(one.losses) for one in found], color=colour, linewidth=2
        )
    left.axhline(0.975, color=INK, linewidth=1, linestyle="--")
    left.set(ylabel="probability that the favourite is better", ylim=(0.48, 1.02))
    left.legend(frameon=False)
    right.axhline(0.005, color=INK, linewidth=1, linestyle="--")
    right.set_ylabel("expected loss of the favourite")
    for axes in (left, right):
        axes.set_xlabel("people that the prior is worth")
        clean(axes)
    return save(figure, path)


def write_plots(folder: Path, seed: int) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    return [
        posterior_chart(folder / "posteriors.svg"),
        difference_chart(folder / "difference.svg"),
        looks_chart(folder / "looks.svg", seed),
        calibration_chart(folder / "calibration.svg", seed),
        prior_chart(folder / "priors.svg"),
    ]
