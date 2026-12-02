"""Text views: colours, aligned tables, the minefield and the pieces of dominoes."""

from __future__ import annotations

import os
import sys
import time
from collections.abc import Iterable, Sequence
from typing import ClassVar, TextIO

from searchgames.domino import DRAW, PASS, PIECES, Piece
from searchgames.minefield import Field, Place

WIDTH = 96  # the line on the table is folded at this width


class Palette:
    """ANSI colours, or none at all when `enabled` is false."""

    CODES: ClassVar[dict[str, str]] = {
        "bold": "1",
        "dim": "2",
        "bad": "31",
        "good": "32",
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
    headers: Sequence[str], rows: Iterable[Sequence[object]], align: str, palette: Palette
) -> list[str]:
    """Aligned columns: `align` has one letter per column, < for left and > for right."""
    cells = [[str(cell) for cell in row] for row in rows]
    widths = [max([len(h)] + [len(row[i]) for row in cells]) for i, h in enumerate(headers)]

    def line(values: Sequence[str]) -> str:
        padded = [
            value.ljust(width) if side == "<" else value.rjust(width)
            for value, width, side in zip(values, widths, align, strict=True)
        ]
        return "  " + "  ".join(padded).rstrip()

    return [palette.paint("head", line(headers)), *(line(row) for row in cells)]


def board(field: Field, state: Place, palette: Palette) -> list[str]:
    """The field as the sapper sees it: '@' is the sapper, '*' a live bomb, 'x' a disarmed one, and the
    other cells show how many live bombs are around them ('.' for none)."""
    cell, live = state
    index = {bomb: i for i, bomb in enumerate(field.bombs)}
    digits = len(str(field.size))
    lines = [" " * (digits + 3) + " ".join(str(c % 10) for c in range(1, field.size + 1))]
    for row in range(field.size):
        marks = []
        for here in range(row * field.size, (row + 1) * field.size):
            number = field.number(here, live)
            if here == cell:
                marks.append(palette.paint("accent", "@"))
            elif here in index and live >> index[here] & 1:
                marks.append(palette.paint("bad", "*"))
            elif here in index:
                marks.append(palette.paint("good", "x"))
            elif number:
                marks.append(palette.paint("warm", str(number)))
            else:
                marks.append(palette.paint("dim", "."))
        lines.append(f"  {row + 1:>{digits}} " + " ".join(marks))
    return lines


def piece_text(piece: Piece) -> str:
    return f"[{piece[0]}|{piece[1]}]"


def pieces_text(pieces: Iterable[Piece]) -> str:
    return " ".join(piece_text(piece) for piece in pieces)


def line_text(line: Sequence[Piece], indent: str) -> list[str]:
    """The line on the table, folded to the width of the screen."""
    if not line:
        return [indent + "(the table is empty)"]
    per_row = (WIDTH - len(indent)) // 5
    return [
        indent + "".join(piece_text(piece) for piece in line[i : i + per_row])
        for i in range(0, len(line), per_row)
    ]


def move_text(move: int) -> str:
    if move == DRAW:
        return "draws"
    if move == PASS:
        return "passes"
    return f"plays {piece_text(PIECES[move])}"


class Screen:
    """Shows one frame after another: drawn over each other on a terminal, one below the other elsewhere."""

    def __init__(self, animate: bool, delay: float) -> None:
        self.redraw = animate and sys.stdout.isatty() and os.environ.get("TERM") != "dumb"
        self.delay = delay if self.redraw else 0.0
        self.first = True

    def show(self, lines: Iterable[str]) -> None:
        if self.redraw:
            print("\033[H\033[2J", end="")
        elif not self.first:
            print()
        self.first = False
        print("\n".join(lines), flush=True)
        time.sleep(self.delay)
