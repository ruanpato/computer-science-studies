"""Charts of the programs with two variables, as SVG files written at run time with matplotlib.

The shapes are computed in fractions, and only the drawing is in floating point."""

import math
from collections.abc import Sequence
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
from matplotlib.axes import Axes

from lp.branch import branch_and_bound
from lp.model import ZERO, Model
from lp.simplex import Step, solve
from lp.text import expression

BLUE, INK, QUIET, LIGHT = "#2a78d6", "#0b0b0b", "#52514e", "#e4e3df"
SURFACE = "#fcfcfb"
PANELS = 12
BEHIND = {"facecolor": SURFACE, "alpha": 0.8, "linewidth": 0, "pad": 1}

Point = tuple[Fraction, Fraction]
Half = tuple[Fraction, Fraction, Fraction]  # a x + b y <= c


def halves(model: Model) -> list[Half]:
    """The program as half planes: an equality is two of them."""
    x, y = model.names
    found: list[Half] = []
    for row in model.constraints:
        a, b, c = row.terms.get(x, ZERO), row.terms.get(y, ZERO), row.right
        if row.relation != ">=":
            found.append((a, b, c))
        if row.relation != "<=":
            found.append((-a, -b, -c))
    for one, (a, b) in zip(model.variables, ((1, 0), (0, 1)), strict=True):
        if one.upper is not None:
            found.append((Fraction(a), Fraction(b), one.upper))
        if one.lower is not None:
            found.append((Fraction(-a), Fraction(-b), -one.lower))
    return found


def crossing(one: Half, other: Half) -> Point | None:
    a, b, c = one
    d, e, f = other
    area = a * e - b * d
    return None if area == 0 else ((c * e - b * f) / area, (a * f - c * d) / area)


def clip(shape: Sequence[Point], half: Half) -> list[Point]:
    """The part of a convex shape in a half plane, corner by corner."""
    a, b, c = half
    kept: list[Point] = []
    for i, here in enumerate(shape):
        before = shape[i - 1]
        over, was = a * here[0] + b * here[1] - c, a * before[0] + b * before[1] - c
        if (over > 0) != (was > 0) and over != 0 and was != 0:
            part = was / (was - over)
            kept.append(
                (
                    before[0] + part * (here[0] - before[0]),
                    before[1] + part * (here[1] - before[1]),
                )
            )
        if over <= 0:
            kept.append(here)
    return kept


def region(model: Model, window: tuple[Point, Point]) -> list[Point]:
    """The corners of the feasible region inside a window."""
    (left, low), (right, high) = window
    shape = [(left, low), (right, low), (right, high), (left, high)]
    for half in halves(model):
        shape = clip(shape, half)
        if not shape:
            break
    return shape


def path(model: Model) -> list[Point]:
    """The points of the simplex method, with the ones of the first phase, and without repeated points."""
    steps: list[Step] = []
    result = solve(model.relaxed(), watch=steps.append)
    x, y = model.names
    points: list[Point] = []
    for step in steps:
        here = result.standard.point(step.tableau.values())
        if not points or points[-1] != (here[x], here[y]):
            points.append((here[x], here[y]))
    return points


def window_of(model: Model, points: Sequence[Point]) -> tuple[Point, Point]:
    """Room for the path and for the corners of the feasible region."""
    found = list(points)
    edges = halves(model)
    for one, other in combinations(edges, 2):
        corner = crossing(one, other)
        if corner and all(a * corner[0] + b * corner[1] <= c for a, b, c in edges):
            found.append(corner)
    ends = []
    for axis in (0, 1):
        low, high = min(p[axis] for p in found), max(p[axis] for p in found)
        room = max((high - low) / 8, Fraction(1, 2))
        ends.append((low - room, high + room))
    return (ends[0][0], ends[1][0]), (ends[0][1], ends[1][1])


def prepare(axes: Axes, model: Model, window: tuple[Point, Point], title: str) -> None:
    axes.spines[["top", "right"]].set_visible(False)
    axes.spines[["left", "bottom"]].set_color(QUIET)
    axes.tick_params(colors=QUIET, labelsize="small")
    axes.set_axisbelow(True)
    axes.set_title(title, loc="left", fontsize="medium", color=INK, pad=10)
    (left, low), (right, high) = window
    axes.set(xlim=(float(left), float(right)), ylim=(float(low), float(high)))
    shape = region(model, window)
    if shape:
        xs, ys = zip(*((float(a), float(b)) for a, b in shape), strict=True)
        axes.fill(xs, ys, facecolor=BLUE, alpha=0.18, linewidth=0)
        axes.plot([*xs, xs[0]], [*ys, ys[0]], color=BLUE, linewidth=1.2)


def grid_points(model: Model, window: tuple[Point, Point]) -> list[tuple[int, int]]:
    """The whole points of the window that are feasible, when both variables are whole and they are not too many."""
    (left, low), (right, high) = window
    if (
        not all(one.integer for one in model.variables)
        or (right - left) * (high - low) > 2500
    ):
        return []
    x, y = model.names
    return [
        (i, j)
        for i in range(math.ceil(left), math.floor(right) + 1)
        for j in range(math.ceil(low), math.floor(high) + 1)
        if not model.broken({x: Fraction(i), y: Fraction(j)})
    ]


def dots(axes: Axes, points: Sequence[tuple[int, int]]) -> None:
    if points:
        axes.scatter(
            *zip(*points, strict=True), s=9, color=QUIET, linewidths=0, zorder=2
        )


def path_chart(model: Model, out: Path) -> Path:
    points = path(model)
    window = window_of(model, points)
    figure, axes = plt.subplots(figsize=(7.5, 5.5), layout="constrained")
    prepare(axes, model, window, f"{model.goal} = {expression(model.objective)}")
    dots(axes, grid_points(model, window))
    (left, low), (right, high) = window
    for row in model.constraints:
        a, b = (row.terms.get(name, ZERO) for name in model.names)
        if not a and not b:
            continue
        sides = [
            (Fraction(1), ZERO, left),
            (Fraction(1), ZERO, right),
            (ZERO, Fraction(1), low),
            (ZERO, Fraction(1), high),
        ]
        ends = sorted(
            {
                p
                for side in sides
                if (p := crossing((a, b, row.right), side))
                and left <= p[0] <= right
                and low <= p[1] <= high
            }
        )
        if len(ends) == 2:
            axes.plot(
                *zip(*((float(p), float(q)) for p, q in ends), strict=True),
                color=QUIET,
                linewidth=1,
                linestyle=(0, (4, 3)),
                zorder=1,
            )
            end = ends[0] if ends[0][0] > left or ends[0][1] < high else ends[-1]
            axes.annotate(
                row.name,
                (float(end[0]), float(end[1])),
                (
                    -6 if end[0] == right else 6,
                    -19 if end[1] > high - (high - low) / 10 else 7,
                ),
                textcoords="offset points",
                ha="right" if end[0] == right else "left",
                fontsize="small",
                color=QUIET,
                bbox=BEHIND,
            )
    xs, ys = zip(*((float(a), float(b)) for a, b in points), strict=True)
    for i in range(len(xs) - 1):
        axes.annotate(
            "",
            (xs[i + 1], ys[i + 1]),
            (xs[i], ys[i]),
            arrowprops={
                "arrowstyle": "-|>",
                "color": INK,
                "linewidth": 1.8,
                "shrinkA": 5,
                "shrinkB": 5,
            },
            zorder=3,
        )
    axes.scatter(xs, ys, s=42, color=INK, edgecolors=SURFACE, linewidths=1.5, zorder=4)
    for i, (a, b) in enumerate(points):
        axes.annotate(
            f"{i + 1}: ({a}, {b})",
            (float(a), float(b)),
            (9, 9),
            textcoords="offset points",
            fontsize="small",
            color=INK,
            bbox=BEHIND,
            zorder=5,
        )
    axes.set_xlabel(model.names[0], color=QUIET)
    axes.set_ylabel(model.names[1], color=QUIET)
    return save(figure, out)


def boxes_chart(model: Model, out: Path) -> Path:
    """One panel for each relaxation of branch and bound, with what is left of the region and its best point."""
    search = branch_and_bound(model)
    window = window_of(model, path(model))
    solved = sorted(
        (node for node in search.nodes if node.solved), key=lambda node: node.solved
    )[:PANELS]
    columns = min(3, len(solved))
    lines = -(-len(solved) // columns)
    figure, panels = plt.subplots(
        lines,
        columns,
        figsize=(4 * columns, 3.1 * lines),
        sharex=True,
        sharey=True,
        squeeze=False,
        layout="constrained",
    )
    x, y = model.names
    whole = grid_points(model, window)
    for axes, node in zip(panels.flat, solved, strict=False):
        rules, place = [], node
        while place.parent is not None:
            rules.append(place.rule)
            place = search.nodes[place.parent]
        prepare(
            axes,
            model.with_bounds(node.bounds),
            window,
            f"#{node.solved} {', '.join(reversed(rules)) or 'everything'}",
        )
        dots(axes, whole)
        if node.point is None:
            axes.annotate(
                "empty", (0.5, 0.5), xycoords="axes fraction", ha="center", color=QUIET
            )
            continue
        here = (float(node.point[x]), float(node.point[y]))
        filled = node.state == "whole"
        axes.scatter(
            *here,
            s=48,
            color=INK if filled else SURFACE,
            edgecolors=INK,
            linewidths=1.6,
            zorder=4,
        )
        axes.annotate(
            f"{model.goal} {model.sign * (node.bound or ZERO)}"
            + (", whole" if filled else ""),
            here,
            (-4, 10),
            textcoords="offset points",
            ha="right" if here[0] > float(window[0][0] + window[1][0]) / 2 else "left",
            fontsize="small",
            color=INK,
            bbox=BEHIND,
            zorder=5,
        )
    for axes in list(panels.flat)[len(solved) :]:
        axes.set_visible(False)
    figure.supxlabel(x, fontsize="medium", color=QUIET)
    figure.supylabel(y, fontsize="medium", color=QUIET)
    return save(figure, out)


def save(figure: plt.Figure, out: Path) -> Path:
    figure.patch.set_facecolor(SURFACE)
    for axes in figure.axes:
        axes.set_facecolor(SURFACE)
    figure.savefig(out, metadata={"Date": None})
    plt.close(figure)
    return out


def write_plots(model: Model, folder: Path) -> list[Path]:
    if len(model.variables) != 2:
        raise ValueError(
            f"a chart needs two variables, and {model.name} has {len(model.variables)}"
        )
    status = solve(model.relaxed()).status
    if status == "infeasible":
        raise ValueError(
            f"{model.name} has no feasible point, so there is no region to draw"
        )
    folder.mkdir(parents=True, exist_ok=True)
    made = [path_chart(model, folder / f"{model.name}-path.svg")]
    if model.integer and status == "optimal":
        made.append(boxes_chart(model, folder / f"{model.name}-boxes.svg"))
    return made
