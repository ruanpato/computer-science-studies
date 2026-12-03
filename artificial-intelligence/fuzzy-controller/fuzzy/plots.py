"""Charts written to SVG or PNG files with matplotlib, which is imported only when a chart is asked for."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

import numpy as np

from fuzzy import exact, stall
from fuzzy.analysis import surface
from fuzzy.inference import METHODS, Grid, Inference, defuzzify
from fuzzy.model import Controller, FuzzySet, Is, Variable

# Neighbouring sets get neighbouring colours of an order that stays distinct for colour-blind readers.
COLOURS = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")
INK, QUIET, GRID = "#191919", "#666666", "#e4e4e4"
RAMP = ("#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e")


def _pyplot():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.edgecolor": QUIET,
            "axes.labelcolor": QUIET,
            "axes.titlesize": 9,
            "axes.titlelocation": "left",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.axisbelow": True,
            "xtick.color": QUIET,
            "ytick.color": QUIET,
            "text.color": INK,
            "grid.color": GRID,
            "svg.hashsalt": "fuzzy",
        }
    )
    return plt


def _save(fig, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, metadata={"Date": None} if path.suffix == ".svg" else None)
    _pyplot().close(fig)
    return path


def _label(variable: Variable) -> str:
    return f"{variable.name} ({variable.unit})" if variable.unit else variable.name


def _colour(index: int) -> str:
    return COLOURS[index % len(COLOURS)]


def _outline(item: FuzzySet) -> tuple[list[float], list[float]]:
    return [float(x) for x in item.corners], [0.0, 1.0, 1.0, 0.0]


def _draw_sets(ax, variable: Variable) -> None:
    low, high = variable.low, variable.high
    for i, item in enumerate(variable.sets):
        ax.plot(*_outline(item), color=_colour(i), linewidth=2, clip_on=False)
        _, b, c, _ = item.corners
        # The name sits over the flat top, or at the end where the set touches the end of the universe.
        if b == low:
            place, side = low, "left"
        elif c == high:
            place, side = high, "right"
        else:
            place, side = (b + c) / 2, "center"
        ax.text(float(place), 1.05, item.name, ha=side, va="bottom")
    ax.set_xlim(float(low), float(high))
    ax.set_ylim(0, 1.2)
    ax.set_yticks([0, 0.5, 1])
    ax.grid(axis="y")


def membership_plot(controller: Controller, path: Path) -> Path:
    """The sets of every variable over its universe."""
    plt = _pyplot()
    variables = (*controller.inputs, controller.output)
    fig, axes = plt.subplots(
        len(variables), figsize=(7, 1.9 * len(variables)), squeeze=False, layout="constrained"
    )
    for ax, variable in zip(axes[:, 0], variables, strict=True):
        _draw_sets(ax, variable)
        ax.set_xlabel(_label(variable))
        ax.set_ylabel("degree")
    fig.suptitle(f"{controller.title}: the sets", x=0.01, ha="left")
    return _save(fig, path)


def _terms(result: Inference, condition) -> list[tuple[Is, float]]:
    """The terms of a condition with their degrees, from left to right."""
    if isinstance(condition, Is):
        degree = float(result.degrees[condition.variable, condition.set])
        return [(condition, 1 - degree if condition.negated else degree)]
    return [pair for part in condition.parts for pair in _terms(result, part)]


def inference_plot(result: Inference, path: Path) -> Path:
    """One row for each rule that fires, then the curve that they make together and its centroid."""
    plt = _pyplot()
    controller, output = result.controller, result.controller.output
    fired = [firing for firing in result.firings if firing.strength > 0]
    columns = len(controller.inputs) + 1
    fig, axes = plt.subplots(
        len(fired) + 1,
        columns,
        figsize=(3.1 * columns, 1.5 * (len(fired) + 1)),
        squeeze=False,
        layout="constrained",
    )
    for row, firing in zip(axes, fired, strict=False):
        strength = float(firing.strength)
        terms = _terms(result, firing.rule.condition)
        for ax, variable in zip(row, controller.inputs, strict=False):
            _frame(ax, variable)
            ax.axhline(strength, color=QUIET, linewidth=0.8, linestyle=":")
            xs, at = variable.grid(601), float(result.used[variable.name])
            mine = [pair for pair in terms if pair[0].variable == variable.name]
            for i, (term, degree) in enumerate(mine):
                degrees = variable.by_name[term.set].sample(xs)
                degrees = 1 - degrees if term.negated else degrees
                ax.plot(xs, degrees, color=COLOURS[0], linewidth=2, alpha=1 - 0.4 * (i > 0))
                ax.plot([at, at], [0, degree], color=INK, linewidth=1)
                ax.plot([at], [degree], "o", color=INK, markersize=5)
            words = [f"{'not ' * term.negated}{term.set} {degree:.2f}" for term, degree in mine]
            ax.set_title(", ".join(words))
        ax = row[-1]
        _frame(ax, output)
        item = output.by_name[firing.rule.output]
        ys = output.grid(601)
        ax.fill_between(ys, np.minimum(item.sample(ys), strength), color=COLOURS[1], alpha=0.35)
        ax.plot(*_outline(item), color=COLOURS[1], linewidth=2)
        ax.axhline(strength, color=QUIET, linewidth=0.8, linestyle=":")
        ax.set_title(f"{item.name}, cut at {strength:.2f}")
    for ax in axes[-1, :-1]:
        ax.axis("off")
    values = "\n".join(
        [
            *(_reading(v, result.used[v.name]) for v in controller.inputs),
            _reading(output, result.output),
        ]
    )
    axes[-1, 0].text(0, 0.5, values, va="center")
    ax = axes[-1, -1]
    _frame(ax, output)
    parts = exact.pieces(output, result.heights)
    xs = [float(x) for piece in parts for x in (piece.start, piece.end)]
    heights = [float(h) for piece in parts for h in (piece.first, piece.last)]
    ax.fill_between(xs, heights, color=COLOURS[1], alpha=0.35)
    ax.plot(xs, heights, color=COLOURS[1], linewidth=2)
    ax.axvline(result.output, color=INK, linewidth=1)
    ax.set_title(f"together; the line is the output, {result.output:.1f}")
    ax.set_xlabel(_label(output))
    for ax, variable in zip(axes[-2], controller.inputs, strict=False):
        ax.set_xlabel(_label(variable))
    return _save(fig, path)


def _reading(variable: Variable, value) -> str:
    return f"{variable.name} = {float(value):.4g} {variable.unit}".rstrip()


def _frame(ax, variable: Variable) -> None:
    ax.set_xlim(float(variable.low), float(variable.high))
    ax.set_ylim(0, 1.05)
    ax.set_yticks([0, 1])


def surface_plot(grid: Grid, path: Path, method: str = "centroid", steps: int = 121) -> Path:
    """The output over both inputs, as a landscape and as a map with lines of equal output."""
    from matplotlib.colors import LinearSegmentedColormap

    plt = _pyplot()
    controller = grid.controller
    first, second = controller.inputs
    axes, values = surface(grid, {first.name: steps, second.name: steps}, method)
    colours = LinearSegmentedColormap.from_list("blue", RAMP)
    low, high = float(controller.output.low), float(controller.output.high)
    fig = plt.figure(figsize=(10, 4.4), layout="constrained")
    land = fig.add_subplot(1, 2, 1, projection="3d")
    x, y = np.meshgrid(axes[second.name], axes[first.name])
    land.plot_surface(
        x, y, values, cmap=colours, vmin=low, vmax=high, rstride=3, cstride=3, linewidth=0
    )
    land.set_xlabel(_label(second))
    land.set_ylabel(_label(first))
    land.view_init(elev=28, azim=-125)
    land.set_zlim(low, high)
    flat = fig.add_subplot(1, 2, 2)
    levels = np.linspace(low, high, 11)
    filled = flat.contourf(x, y, values, levels=levels, cmap=colours, vmin=low, vmax=high)
    flat.contour(x, y, values, levels=levels, colors="white", linewidths=0.8)
    flat.set_xlabel(_label(second))
    flat.set_ylabel(_label(first))
    fig.colorbar(filled, ax=flat, label=_label(controller.output))
    fig.suptitle(f"{controller.title}: the control surface ({method})", x=0.01, ha="left")
    return _save(fig, path)


def methods_plot(result: Inference, path: Path) -> Path:
    """The same curve, and where each method of defuzzification reads it."""
    plt = _pyplot()
    output = result.controller.output
    fig, ax = plt.subplots(figsize=(7, 3.4), layout="constrained")
    ax.fill_between(result.ys, result.curve, color=COLOURS[0], alpha=0.25)
    ax.plot(result.ys, result.curve, color=COLOURS[0], linewidth=2)
    top = float(result.curve.max())
    values = {m: float(defuzzify(result.ys, result.curve, m)) for m in METHODS}
    # The lines get shorter to the right, so that none crosses the name of another.
    for i, (method, value) in enumerate(sorted(values.items(), key=lambda pair: -pair[1])):
        height = top * (1.14 + 0.13 * i)
        ax.plot([value, value], [0, height], color=INK, linewidth=1)
        ax.plot([value], [height], "o", color=INK, markersize=4)
        right = value > float(output.low + (output.high - output.low) * 3 / 4)
        ax.annotate(
            f"{method}: {value:.1f}",
            (value, height),
            xytext=(-6 if right else 6, 0),
            textcoords="offset points",
            ha="right" if right else "left",
            va="center",
        )
    ax.set_xlim(float(output.low), float(output.high))
    ax.set_ylim(0, top * 1.8)
    ax.set_yticks([0, top], ["0", f"{top:.2f}"])
    ax.set_xlabel(_label(output))
    ax.set_ylabel("degree")
    ax.set_title(", ".join(_reading(v, result.used[v.name]) for v in result.controller.inputs))
    return _save(fig, path)


def afternoon_plot(runs: Mapping[str, stall.Afternoon], path: Path) -> Path:
    """Temperature, humidity and fan of several controllers over the same afternoon."""
    plt = _pyplot()
    fig, axes = plt.subplots(3, figsize=(8, 6.8), sharex=True, layout="constrained")
    panels = (
        ("temperature", "temperature (°C)", stall.MELTS, "the brigadeiros melt"),
        ("humidity", "humidity (%)", stall.SOGGY, "the sprinkles get soggy"),
        ("fan", "fan (%)", stall.WINDY, "the paper cups leave"),
    )
    for ax, (name, label, limit, what) in zip(axes, panels, strict=True):
        for start, end in stall.POTS:
            ax.axvspan(start / 60 + 14, end / 60 + 14, color="#efefef", linewidth=0)
        for i, (title, run) in enumerate(runs.items()):
            values = getattr(run, name)
            style = {"drawstyle": "steps-post"} if name == "fan" else {}
            hours = run.minutes / 60 + 14
            ax.plot(hours, values, color=_colour(i), linewidth=2, label=title, **style)
        ax.axhline(limit, color=QUIET, linewidth=1, linestyle="--")
        ax.set_title(f"dashed: {limit:g}, where {what}", color=QUIET)
        ax.set_ylabel(label)
        ax.grid(axis="y")
    fig.legend(
        *axes[0].get_legend_handles_labels(),
        loc="outside lower center",
        ncols=len(runs),
        frameon=False,
    )
    fig.suptitle("An afternoon at the stall; grey: a pot is on the stove", x=0.01, ha="left")
    axes[-1].set_xlim(14, 18)
    axes[-1].set_xticks(range(14, 19), [f"{hour}:00" for hour in range(14, 19)])
    return _save(fig, path)
