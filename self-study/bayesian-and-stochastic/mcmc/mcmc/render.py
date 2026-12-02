"""Traces, autocorrelations and maps as lines of ASCII text. The tables come from the work on Markov chains."""

from collections.abc import Sequence

import numpy as np

from markov.render import Style
from mcmc.models import Surface

SHADES = " .:-=+*#"


def trace(
    draws: np.ndarray, style: Style, rows: int = 11, width: int = 72
) -> list[str]:
    """One quantity through time, one digit for each chain: every column is one draw out of many, from each chain.

    A healthy trace looks like grass. '*' marks a cell that several chains share.
    """
    chains, length = draws.shape
    picked = np.linspace(0, length - 1, min(width, length)).astype(int)
    shown = draws[:, picked]
    low, high = float(shown.min()), float(shown.max())
    span = high - low or 1.0
    canvas = [[" "] * len(picked) for _ in range(rows)]
    for chain in range(chains):
        for column, value in enumerate(shown[chain]):
            row = rows - 1 - round((value - low) / span * (rows - 1))
            cell = canvas[row][column]
            mark = str((chain + 1) % 10)
            canvas[row][column] = mark if cell in (" ", mark) else "*"
    labels = {0: high, rows - 1: low, rows // 2: (high + low) / 2}
    lines = []
    for row, cells in enumerate(canvas):
        label = f"{labels[row]:>9.4g}" if row in labels else " " * 9
        lines.append(f"{style.dim(label)} |{''.join(cells)}".rstrip())
    lines.append(style.dim(f"{'draw':>9}  1{length:>{len(picked) - 1},}"))
    return lines


def correlogram(
    values: Sequence[float], lags: Sequence[int], style: Style, width: int = 40
) -> list[str]:
    """The autocorrelation at some lags, with a bar to the right for a positive one and to the left for a negative."""
    lines = [style.bold(f"{'lag':>5}  {'autocorrelation':>15}")]
    for lag in lags:
        value = float(values[lag])
        bar = round(abs(value) * width)
        side = "#" if value >= 0 else "-"
        lines.append(f"{lag:>5}  {value:>15.3f}  {side * bar}".rstrip())
    return lines


def density_map(
    surface: Surface, visited: np.ndarray, style: Style, trail: int = 12
) -> list[str]:
    """The density as shades, with the places of a chain: 'o' for the old ones, '+' for the last and '@' for now."""
    rows, columns = surface.density.shape
    levels = (surface.density**0.5 * (len(SHADES) - 1)).round().astype(int)
    canvas = [[style.dim(SHADES[level]) for level in row] for row in levels[::-1]]

    def cell(place: np.ndarray) -> tuple[int, int] | None:
        x = (place[0] - surface.x[0]) / (surface.x[-1] - surface.x[0])
        y = (place[1] - surface.y[0]) / (surface.y[-1] - surface.y[0])
        if not (0 <= x <= 1 and 0 <= y <= 1):
            return None
        return rows - 1 - round(y * (rows - 1)), round(x * (columns - 1))

    for age, place in zip(range(len(visited) - 1, -1, -1), visited, strict=True):
        where = cell(place)
        if where:
            mark = "@" if age == 0 else "+" if age < trail else "o"
            canvas[where[0]][where[1]] = (
                style.red(mark) if age == 0 else style.green(mark)
            )
    lines = []
    for row, cells in enumerate(canvas):
        shown = {
            0: surface.y[-1],
            rows // 2: surface.y[rows // 2],
            rows - 1: surface.y[0],
        }
        label = f"{shown[row]:>7.3g}" if row in shown else " " * 7
        lines.append(f"{label} |{''.join(cells)}|")
    left, right = f"{surface.x[0]:.3g}", f"{surface.x[-1]:.3g}"
    lines.append(f"{'':>9}{left}{right:>{columns - len(left)}}")
    return lines
