"""The charts, as SVG files written at run time with matplotlib."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes

from bayesnet import exact, library, report
from bayesnet.sampling import METHODS

COLOURS = dict(zip(METHODS, ("#eb6834", "#1baf7a", "#2a78d6"), strict=True))
INK, QUIET, LIGHT = "#0b0b0b", "#52514e", "#e4e3df"
COUNTS = (100, 300, 1000, 3000, 10_000, 30_000)


def clean(axes: Axes) -> None:
    axes.spines[["top", "right"]].set_visible(False)
    axes.spines[["left", "bottom"]].set_color(QUIET)
    axes.tick_params(colors=QUIET)
    axes.grid(True, color=LIGHT, linewidth=0.8)
    axes.set_axisbelow(True)


def save(figure: plt.Figure, path: Path) -> Path:
    figure.tight_layout()
    figure.savefig(path, metadata={"Date": None})
    plt.close(figure)
    return path


def question(name: str) -> tuple:
    network, usual = library.load(name), library.QUESTIONS[name]
    return network, usual.query, network.evidence(usual.evidence)


def error_chart(path: Path, seed: int) -> Path:
    """The error of each sampler on two questions, with the line that theory draws for it."""
    figure, panels = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True)
    for axes, name in zip(panels, ("alarm", "cat"), strict=True):
        results = report.growth(*question(name), COUNTS, 40, seed)
        for one in results:
            colour = COLOURS[one.method]
            axes.loglog(
                COUNTS, one.expected, color=colour, linestyle="--", linewidth=1.2
            )
            axes.loglog(
                COUNTS, one.measured, "o", color=colour, markersize=6, label=one.method
            )
        axes.set_title(name, loc="left", fontsize="medium")
        axes.set_xlabel("samples")
        clean(axes)
    panels[0].set_ylabel("error: dots measured, lines expected")
    panels[0].legend(frameon=False)
    return save(figure, path)


def running_chart(path: Path, seed: int) -> Path:
    """One run of each sampler: its answer after every sample, beside the exact one."""
    network, query, evidence = question("cat")
    truth = float(exact.elimination(network, query, evidence).probabilities[0])
    top = 10_000
    figure, axes = plt.subplots(figsize=(8, 4.5))
    for method in METHODS:
        rng = np.random.default_rng([seed, METHODS.index(method)])
        shares = report.running_shares(method, network, query, evidence, 2, top, rng)
        steps = np.arange(1, top + 1)
        axes.semilogx(
            steps, shares[0], color=COLOURS[method], linewidth=1.5, label=method
        )
    axes.axhline(truth, color=INK, linewidth=1, linestyle="--", label="exact")
    axes.set_xlim(10, top)
    axes.set_ylim(0, 1)
    axes.set_xlabel("samples")
    axes.set_ylabel(f"P({query} = {network[query].states[0]} | evidence)")
    axes.legend(frameon=False, ncols=4, loc="upper right")
    clean(axes)
    return save(figure, path)


def order_chart(path: Path) -> Path:
    """The multiplications of two orders of elimination on a growing office."""
    sizes = list(range(2, 21, 2))
    work: dict[str, list[int]] = {"forward": [], "min-fill": []}
    for size in sizes:
        for trial in report.race_orders(*report.gossip_question(size)):
            if trial.how in work:
                work[trial.how].append(trial.multiplications or 0)
    figure, axes = plt.subplots(figsize=(8, 4.5))
    labels = {"forward": "the secret first", "min-fill": "the secret last (min-fill)"}
    for how, colour in (("forward", "#eb6834"), ("min-fill", "#2a78d6")):
        axes.semilogy(
            sizes, work[how], "o-", color=colour, linewidth=1.5, label=labels[how]
        )
    axes.set_xticks(sizes)
    axes.set_xlabel("colleagues")
    axes.set_ylabel("multiplications")
    axes.legend(frameon=False)
    clean(axes)
    return save(figure, path)


def write_plots(folder: Path, seed: int) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    return [
        error_chart(folder / "errors.svg", seed),
        running_chart(folder / "running.svg", seed),
        order_chart(folder / "orders.svg"),
    ]
