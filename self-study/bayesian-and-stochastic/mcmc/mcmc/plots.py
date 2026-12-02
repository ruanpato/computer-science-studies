"""The charts, as SVG files written at run time with matplotlib."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes

from mcmc import diagnostics
from mcmc.models import load_model, surface
from mcmc.report import SAMPLERS, Plan, health, sample

COLOURS = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100")
INK, QUIET, LIGHT = "#0b0b0b", "#52514e", "#e4e3df"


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


def trace_chart(path: Path, seed: int) -> Path:
    """The same model three times: steps of a good size, steps that are too small, and two hills that no step joins."""
    cases = (
        ("mugs", 2.4, "p, steps of a good size"),
        ("mugs", 0.05, "p, steps that are too small"),
        ("hills", 0.3, "x, two hills and small steps"),
    )
    figure, panels = plt.subplots(3, 1, figsize=(8, 7))
    for axes, (name, scale, title) in zip(panels, cases, strict=True):
        model = load_model(name)
        run = sample(model, Plan(draws=1000, warmup=500, scale=scale, seed=seed))
        values = model.natural(run.draws)[..., 0]
        for chain, colour in zip(values, COLOURS, strict=True):
            axes.plot(chain, color=colour, linewidth=0.8)
        found = health(model, run)[0]
        axes.set_title(
            f"{title}: R-hat {found.rhat:.2f}, {found.effective:,.0f} effective draws",
            loc="left", fontsize="medium",
        )  # fmt: skip
        clean(axes)
    panels[-1].set_xlabel("draw; one colour for each of the four chains")
    return save(figure, path)


def autocorrelation_chart(path: Path, seed: int) -> Path:
    """How long each sampler remembers on the ridge, with the exact curve of Gibbs sampling."""
    model = load_model("ridge")
    lags = np.arange(61)
    figure, axes = plt.subplots(figsize=(7, 4))
    for name, colour in zip(SAMPLERS, COLOURS, strict=False):
        run = sample(model, Plan(name, draws=5000, seed=seed))
        rho = diagnostics.autocorrelation(run.draws[..., 0], 60)
        axes.plot(lags, rho, color=colour, linewidth=2, label=name)
    axes.plot(
        lags,
        0.95 ** (2 * lags),
        color=INK,
        linestyle=":",
        label="gibbs, exact: 0.95^(2 lag)",
    )
    axes.set_xlabel("lag")
    axes.set_ylabel("autocorrelation of x")
    axes.set_title("Two normals with a correlation of 0.95")
    axes.legend(fontsize="small", frameon=False)
    clean(axes)
    return save(figure, path)


def posterior_chart(path: Path, seed: int) -> Path:
    """The draws of Metropolis beside the closed form of the Beta-Binomial model."""
    model = load_model("mugs")
    values = model.natural(sample(model, Plan(seed=seed)).draws)[..., 0]
    exact = model.exact[0]
    figure, axes = plt.subplots(figsize=(7, 4))
    axes.hist(
        values.ravel(), bins=50, density=True, color=COLOURS[0], rwidth=0.9,
        label=f"{values.size:,} draws",
    )  # fmt: skip
    axes.plot(
        exact.grid, exact.density, color=COLOURS[1], linewidth=2, label="Beta(17, 13)"
    )
    axes.set_xlim(0.15, 0.95)
    axes.set_xlabel("share of walks with a broken mug")
    axes.set_ylabel("density")
    axes.set_title("Metropolis never saw the closed form")
    axes.legend(fontsize="small", frameon=False)
    clean(axes)
    return save(figure, path)


def tuning_chart(path: Path, seed: int) -> Path:
    """Effective draws and accepted proposals against the size of the proposal, in two panels that share the scale."""
    model = load_model("mugs")
    scales = np.geomspace(0.1, 30, 16)
    accepted, effective = [], []
    for scale in scales:
        run = sample(model, Plan(scale=float(scale), seed=seed))
        accepted.append(run.acceptance)
        effective.append(health(model, run)[0].effective)
    figure, panels = plt.subplots(2, 1, figsize=(7, 5.5), sharex=True)
    for axes, values, label in zip(
        panels,
        (effective, accepted),
        ("effective draws of 20,000", "share accepted"),
        strict=True,
    ):
        axes.plot(scales, values, color=COLOURS[0], linewidth=2, marker="o")
        axes.set_ylabel(label)
        axes.set_ylim(bottom=0)
        clean(axes)
    panels[0].set_title(
        "Steps that are too small crawl, and steps that are too large fail"
    )
    panels[1].set_xscale("log")
    panels[1].set_xlabel("scale of the proposal")
    return save(figure, path)


def path_chart(path: Path, seed: int) -> Path:
    """Sixty consecutive draws of each sampler on the ridge, after the same warm-up."""
    model = load_model("ridge")
    chart = surface(model, 120, 120, reach=3.2)
    figure, panels = plt.subplots(1, 3, figsize=(10, 3.9), sharey=True)
    for axes, name, colour in zip(panels, SAMPLERS, COLOURS, strict=False):
        run = sample(model, Plan(name, chains=2, draws=60, warmup=500, seed=seed))
        places = run.draws[0]
        axes.contour(chart.x, chart.y, chart.density, colors=QUIET, linewidths=0.7)
        axes.plot(
            places[:, 0],
            places[:, 1],
            color=colour,
            linewidth=1,
            marker="o",
            markersize=3,
        )
        axes.set_title(name, fontsize="medium")
        axes.set_aspect("equal")
        clean(axes)
    figure.suptitle("Sixty draws after the warm-up")
    return save(figure, path)


def write_plots(folder: str, seed: int) -> list[Path]:
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams["svg.hashsalt"] = "mcmc"
    plt.rcParams["svg.fonttype"] = "none"
    return [
        trace_chart(out / "traces.svg", seed),
        autocorrelation_chart(out / "autocorrelation.svg", seed),
        posterior_chart(out / "posterior.svg", seed),
        tuning_chart(out / "tuning.svg", seed),
        path_chart(out / "paths.svg", seed),
    ]
