"""How the program writes colours and tables in a terminal."""

import os
import re
import sys
from collections.abc import Iterable, Sequence

CODES = {"bold": "1", "red": "31", "green": "32", "cyan": "36"}


class Painter:
    """Colours a text, or leaves it as it is when colours are off."""

    def __init__(self, no_color: bool) -> None:
        self.colors = (
            not no_color and not os.environ.get("NO_COLOR") and os.environ.get("TERM") != "dumb" and sys.stdout.isatty()
        )

    def __call__(self, text: str, color: str) -> str:
        return f"\033[{CODES[color]}m{text}\033[0m" if self.colors else text


def visible_length(text: str) -> int:
    return len(re.sub(r"\033\[\d+m", "", text))


def table(titles: Sequence[str], rows: Iterable[Sequence[object]], paint: Painter, digits: int = 3) -> str:
    """Aligned columns, two spaces apart, with the numbers against the right, where -inf is one."""
    body = [["-" if cell is None else cell for cell in row] for row in rows]
    right = [
        bool(body) and all(isinstance(row[i], int | float) or row[i] in ("-", "-inf") for row in body)
        for i in range(len(titles))
    ]
    lines = [[paint(title, "bold") for title in titles]] + [
        [f"{cell:.{digits}f}" if isinstance(cell, float) else str(cell) for cell in row] for row in body
    ]
    widths = [max(visible_length(line[i]) for line in lines) for i in range(len(titles))]

    def padded(cell: str, i: int) -> str:
        spaces = " " * (widths[i] - visible_length(cell))
        return spaces + cell if right[i] else cell + spaces

    return "\n".join(("  " + "  ".join(padded(cell, i) for i, cell in enumerate(line))).rstrip() for line in lines)
