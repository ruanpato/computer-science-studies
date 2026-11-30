"""Text views: colours, aligned tables, matrices, a line chart of the loss and a map of the classes."""

from __future__ import annotations

import math
import os
from typing import TYPE_CHECKING, ClassVar

import numpy as np

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from typing import TextIO


class Palette:
    """ANSI colours, or none at all when `enabled` is false."""

    CODES: ClassVar[dict[str, str]] = {
        "bold": "1",
        "dim": "2",
        "good": "32",
        "bad": "31",
        "warm": "33",
        "head": "36",
        "accent": "35",
    }

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def paint(self, style: str | None, text: str) -> str:
        if not self.enabled or not style:
            return text
        return f"\033[{self.CODES[style]}m{text}\033[0m"


def wants_color(no_color: bool, stream: TextIO) -> bool:
    """Colours only on a terminal, and never with --no-color or the NO_COLOR variable."""
    return not no_color and not os.environ.get("NO_COLOR") and stream.isatty()


def table(
    headers: Sequence[str],
    rows: Sequence[Sequence[object]],
    align: str,
    palette: Palette,
    styles: Sequence[str | None] | None = None,
    indent: str = "  ",
) -> list[str]:
    """Aligned columns: `align` has one letter per column, < for left and > for right."""
    cells = [[str(cell) for cell in row] for row in rows]
    widths = [max([len(h)] + [len(row[i]) for row in cells]) for i, h in enumerate(headers)]

    def line(values: Sequence[str]) -> str:
        padded = [
            value.ljust(width) if side == "<" else value.rjust(width)
            for value, width, side in zip(values, widths, align, strict=True)
        ]
        return "  ".join(padded).rstrip()

    out = [indent + palette.paint("head", line(headers))]
    for i, row in enumerate(cells):
        style = styles[i] if styles else None
        out.append(indent + palette.paint(style, line(row)))
    return out


def number(value: float, digits: int = 4) -> str:
    """A fixed-point number without a negative zero."""
    text = f"{value:.{digits}f}"
    return text[1:] if text.startswith("-") and float(text) == 0 else text


def matrix(name: str, values, digits: int = 4, indent: str = "  ") -> list[str]:
    """A vector or a matrix, one row per line, with its name and shape on the first line."""
    values = np.atleast_2d(np.asarray(values, dtype=float))
    cells = [[number(v, digits) for v in row] for row in values]
    width = max(len(c) for row in cells for c in row)
    shape = "x".join(map(str, values.shape))
    lines = [f"{indent}{name} ({shape})"]
    for row in cells:
        lines.append(indent + "  [ " + "  ".join(c.rjust(width) for c in row) + " ]")
    return lines


SYMBOLS = "*o+x#%"


def line_chart(
    series: dict[str, Sequence[float]],
    palette: Palette,
    width: int = 60,
    height: int = 12,
    x_label: str = "epoch",
    log: bool = False,
) -> list[str]:
    """A text chart of one or more curves that share the x axis (0..len-1). Each curve has a symbol;
    a cell where two curves meet shows the later one."""
    lengths = {len(v) for v in series.values()}
    count = max(lengths)
    all_values = [v for values in series.values() for v in values]

    def scale(v: float) -> float:
        return math.log10(max(v, 1e-12)) if log else v

    low, high = min(map(scale, all_values)), max(map(scale, all_values))
    span = high - low or 1.0
    columns = min(width, count)
    grid = [[" "] * columns for _ in range(height)]
    colours = ["warm", "good", "accent", "head", "bad", "bold"]
    for k, values in enumerate(series.values()):
        for col in range(columns):
            i = round(col * (len(values) - 1) / max(columns - 1, 1))
            row = round((high - scale(values[i])) / span * (height - 1))
            grid[row][col] = palette.paint(colours[k % len(colours)], SYMBOLS[k % len(SYMBOLS)])

    def label(value: float) -> str:
        return number(10**value if log else value, 4)

    labels = [label(high), label((high + low) / 2), label(low)]
    pad = max(len(s) for s in labels)
    lines = []
    for r, row in enumerate(grid):
        tag = labels[0] if r == 0 else labels[2] if r == height - 1 else ""
        if r == (height - 1) // 2 and height > 2:
            tag = labels[1]
        lines.append((f"  {tag.rjust(pad)} |" + "".join(row)).rstrip())
    lines.append("  " + " " * pad + " +" + "-" * columns)
    last = str(count - 1)
    lines.append("  " + " " * pad + "  0" + last.rjust(columns - 1) + f"  {x_label}")
    if len(series) > 1 or log:
        legend = "   ".join(
            f"{palette.paint(colours[k % len(colours)], SYMBOLS[k % len(SYMBOLS)])} {name}"
            for k, name in enumerate(series)
        )
        lines.append("  " + " " * pad + "  " + legend + ("   (log scale)" if log else ""))
    return lines


def class_map(
    classify: Callable[[np.ndarray], np.ndarray],
    extent: float,
    palette: Palette,
    rows: int = 13,
    columns: int = 29,
    marks: str = ".#",
) -> list[str]:
    """The class of each cell of a grid over [-extent, extent]^2, the top row at y = +extent.
    A character is about twice as tall as it is wide, hence twice as many columns as rows."""
    xs = np.linspace(-extent, extent, columns)
    ys = np.linspace(extent, -extent, rows)
    gx, gy = np.meshgrid(xs, ys)
    classes = classify(np.column_stack([gx.ravel(), gy.ravel()])).reshape(rows, columns)
    styles = [None, "warm"]
    return ["".join(palette.paint(styles[c], marks[c]) for c in row) for row in classes.astype(int)]


def side_by_side(panels: Sequence[tuple[str, list[str]]], gap: int = 4, indent: str = "  "):
    """Panels with a title each, printed next to each other."""
    width = max(len(_plain(line)) for _, lines in panels for line in lines + [""])
    width = max([width] + [len(title) for title, _ in panels])
    height = max(len(lines) for _, lines in panels)
    out = [indent + (" " * gap).join(title.ljust(width) for title, _ in panels).rstrip()]
    for r in range(height):
        parts = []
        for _, lines in panels:
            line = lines[r] if r < len(lines) else ""
            parts.append(line + " " * (width - len(_plain(line))))
        out.append(indent + (" " * gap).join(parts).rstrip())
    return out


def _plain(text: str) -> str:
    """The text without ANSI colour codes, to measure its width."""
    out, skip = [], False
    for ch in text:
        if ch == "\033":
            skip = True
        elif skip and ch == "m":
            skip = False
        elif not skip:
            out.append(ch)
    return "".join(out)


SHADES = " .:-=+*#%@"


def digit_image(pixels: np.ndarray) -> list[str]:
    """An 8x8 image of values in [0, 1] drawn with characters, two per pixel."""
    img = np.asarray(pixels).reshape(8, 8)
    return [
        "".join(SHADES[min(int(v * (len(SHADES) - 1) + 0.5), len(SHADES) - 1)] * 2 for v in row)
        for row in img
    ]
