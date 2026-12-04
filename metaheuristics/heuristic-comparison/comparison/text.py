"""Text for the terminal: tables, bars and optional colours."""

from collections.abc import Sequence

CODES = {"bold": "1", "green": "32", "red": "31", "dim": "2"}


class Style:
    def __init__(self, colour: bool) -> None:
        self.colour = colour

    def __call__(self, name: str, text: str) -> str:
        return f"\033[{CODES[name]}m{text}\033[0m" if self.colour else text


def table(
    header: Sequence[str],
    rows: Sequence[Sequence[str]],
    style: Style,
    left: int = 1,
    colours: Sequence[str] = (),
) -> list[str]:
    """Aligned lines. The first columns go to the left, the others to the right, and a row can have a colour."""
    widths = [max(map(len, column)) for column in zip(header, *rows, strict=True)]

    def line(cells: Sequence[str]) -> str:
        placed = [
            cell.ljust(width) if i < left else cell.rjust(width)
            for i, (cell, width) in enumerate(zip(cells, widths, strict=True))
        ]
        return ("  " + "  ".join(placed)).rstrip()

    lines = [style("bold", line(header))]
    for i, row in enumerate(rows):
        colour = colours[i] if i < len(colours) else ""
        lines.append(style(colour, line(row)) if colour else line(row))
    return lines


def box(five: Sequence[float], low: float, high: float, width: int) -> str:
    """The least, the quartiles and the largest of some numbers, drawn between two ends: |--[==#==]--|."""
    places = [round((value - low) / (high - low) * (width - 1)) for value in five]
    least, first, middle, third, most = places
    cells = [" "] * width
    for place in range(least, most + 1):
        cells[place] = "-"
    cells[least] = cells[most] = "|"
    for place in range(first, third + 1):
        cells[place] = "="
    if third > first:
        cells[first], cells[third] = "[", "]"
    cells[middle] = "#"
    return "".join(cells)
