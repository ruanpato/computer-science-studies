"""Colours, tables and small pictures made of characters."""

from __future__ import annotations

import os
from collections.abc import Sequence
from fractions import Fraction
from typing import ClassVar, TextIO

import numpy as np

from fuzzy.language import plain
from fuzzy.model import FuzzySet, Variable

BLOCKS = " ▁▂▃▄▅▆▇█"
WIDTH = 61


class Palette:
    """ANSI colours, or none at all when `enabled` is false."""

    CODES: ClassVar[dict[str, str]] = {
        "bold": "1",
        "dim": "2",
        "bad": "31",
        "good": "32",
        "warm": "33",
        "head": "36",
    }

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def paint(self, style: str, text: str) -> str:
        return f"\033[{self.CODES[style]}m{text}\033[0m" if self.enabled else text

    def shade(self, share: float, text: str) -> str:
        """Text on a blue background, darker for a larger share, from 0 to 1."""
        if not self.enabled:
            return text
        code = (195, 153, 111, 69, 27, 19)[min(int(share * 6), 5)]
        ink = 15 if share >= 0.5 else 16
        return f"\033[38;5;{ink};48;5;{code}m{text}\033[0m"


def wants_color(no_color: bool, stream: TextIO) -> bool:
    """Colours only on a terminal, and never with --no-color or the NO_COLOR variable."""
    return not no_color and not os.environ.get("NO_COLOR") and stream.isatty()


def table(headers: Sequence[str], rows: Sequence[Sequence[object]], align: str, p: Palette) -> str:
    """Aligned columns: `align` has one letter per column, < for left and > for right."""
    cells = [[str(cell) for cell in row] for row in rows]
    widths = [max([len(h)] + [len(row[i]) for row in cells]) for i, h in enumerate(headers)]

    def line(values: Sequence[str]) -> str:
        padded = [
            value.ljust(width) if side == "<" else value.rjust(width)
            for value, width, side in zip(values, widths, align, strict=True)
        ]
        return "  " + "  ".join(padded).rstrip()

    return "\n".join([p.paint("head", line(headers)), *map(line, cells)])


def fraction(value: object) -> str:
    """A number as a fraction and as a decimal, as in '2/3 = 0.6667', when the fraction is short."""
    if isinstance(value, int) or (isinstance(value, Fraction) and value.denominator == 1):
        return str(int(value))
    decimal = f"{float(value):.4f}"
    if isinstance(value, Fraction) and len(str(value)) <= 11:
        return f"{value} = {decimal}"
    return decimal


def amount(value: float, unit: str) -> str:
    """'45.56 %', '28 °C'."""
    return f"{plain(round(float(value), 2))} {unit}".rstrip()


def curve(values: np.ndarray) -> str:
    """Numbers from 0 to 1 as a row of blocks; anything above zero shows."""
    levels = np.ceil(np.clip(values, 0, 1) * (len(BLOCKS) - 1) - 1e-9).astype(int)
    return "".join(BLOCKS[level] for level in levels)


def scale(variable: Variable, width: int = WIDTH) -> str:
    """The ends and the middle of a universe, under a row of the same width."""
    low, high = variable.low, variable.high
    left, middle, right = plain(low), plain((low + high) / 2), plain(high)
    start = left.ljust((width - len(middle)) // 2) + middle
    return start + right.rjust(width - len(start))


def sets(variable: Variable, p: Palette, width: int = WIDTH) -> list[str]:
    """The sets of a variable, one row each, over its universe."""
    xs = variable.grid(width)
    names = max(len(item.name) for item in variable.sets)
    lines = []
    for item in variable.sets:
        corners = " ".join(plain(corner) for corner in _written(item))
        row = curve(item.sample(xs))
        lines.append(
            f"{item.name.ljust(names)} |{row}| {p.paint('dim', f'{item.shape} {corners}')}"
        )
    lines.append(" " * (names + 2) + scale(variable, width))
    return lines


def _written(item: FuzzySet) -> list[Fraction]:
    """The corners as the file writes them: a triangle has three."""
    a, b, c, d = item.corners
    return [a, b, d] if item.shape == "triangle" else [a, b, c, d]


def bar(value: float, low: float, high: float, width: int = 40) -> str:
    """A horizontal bar with a resolution of one eighth of a character."""
    eighths = round((value - low) / (high - low) * width * 8)
    full, rest = divmod(max(eighths, 0), 8)
    return "█" * full + (" ▏▎▍▌▋▊▉"[rest] if rest else "")


def line_chart(series: np.ndarray, low: float, high: float, rows: int, width: int) -> list[str]:
    """The mean of each slice of a series, drawn over several rows of blocks."""
    parts = np.array([part.mean() for part in np.array_split(series, width)])
    level = np.clip((parts - low) / (high - low), 0, 1) * rows
    return [curve(np.clip(level - row, 0, 1)) for row in reversed(range(rows))]
