"""Text for the terminal: numbers, sums, tables and optional colours."""

from collections.abc import Mapping, Sequence
from fractions import Fraction

CODES = {"bold": "1", "green": "32", "red": "31", "dim": "2"}


class Style:
    def __init__(self, colour: bool) -> None:
        self.colour = colour

    def __call__(self, name: str, text: str) -> str:
        return f"\033[{CODES[name]}m{text}\033[0m" if self.colour else text


def table(
    header: Sequence[str], rows: Sequence[Sequence[str]], style: Style, left: int = 1
) -> list[str]:
    """Aligned lines: the first columns to the left, and the others to the right."""
    widths = [max(map(len, column)) for column in zip(header, *rows, strict=True)]
    lines = []
    for cells in (header, *rows):
        placed = [
            cell.ljust(width) if i < left else cell.rjust(width)
            for i, (cell, width) in enumerate(zip(cells, widths, strict=True))
        ]
        lines.append(("  " + "  ".join(placed)).rstrip())
    return [style("bold", lines[0]), *lines[1:]]


def with_decimals(value: Fraction) -> str:
    """375/4 = 93.75, 13/3 = 4.333... and 4."""
    if value.denominator == 1:
        return str(value)
    short = value * 1000
    if short.denominator == 1:
        return (
            f"{value} = {float(value):g}"
            if abs(value) < 1000
            else f"{value} = {float(value):.3f}".rstrip("0")
        )
    cut = int(short) / 1000
    return f"{value} = {'-' if value < 0 and cut == 0 else ''}{cut:.3f}..."


def expression(terms: Mapping[str, Fraction]) -> str:
    """2 x - 3/2 y + z."""
    words = []
    for name, factor in terms.items():
        if factor:
            size = "" if abs(factor) == 1 else f"{abs(factor)} "
            sign = "-" if factor < 0 else "+"
            words.append(f"{sign} {size}{name}")
    text = " ".join(words) or "0"
    if text.startswith("+ "):
        return text[2:]
    return "-" + text[2:] if text.startswith("- ") else text


def several(count: int, one: str, many: str = "") -> str:
    return f"{count:,} {one if count == 1 else many or one + 's'}"
