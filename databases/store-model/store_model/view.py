"""How the program writes colours, tables and sets of attributes in a terminal."""

import os
import re
import sys
from collections.abc import Iterable, Sequence

CODES = {"bold": "1", "red": "31", "green": "32", "yellow": "33", "cyan": "36"}


class Painter:
    """Colours a text, or leaves it as it is when colours are off."""

    def __init__(self, colors: bool) -> None:
        self.colors = colors

    def __call__(self, text: str, color: str) -> str:
        return f"\033[{CODES[color]}m{text}\033[0m" if self.colors else text


def wants_colors(no_color: bool) -> bool:
    return (
        not no_color
        and not os.environ.get("NO_COLOR")
        and os.environ.get("TERM") != "dumb"
        and sys.stdout.isatty()
    )


def visible_length(text: str) -> int:
    return len(re.sub(r"\033\[\d+m", "", text))


def table(titles: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    """Aligned columns, two spaces apart."""
    lines = [[str(cell) for cell in row] for row in (titles, *rows)]
    widths = [max(visible_length(line[i]) for line in lines) for i in range(len(titles))]
    return "\n".join(
        "  ".join(
            cell + " " * (width - visible_length(cell))
            for cell, width in zip(line, widths, strict=True)
        ).rstrip()
        for line in lines
    )


def attributes(names: Iterable[str], order: Sequence[str]) -> str:
    """{a, b}, in the order of the columns of the table."""
    return "{" + ", ".join(sorted(names, key=list(order).index)) + "}"
