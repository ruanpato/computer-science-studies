"""Text output: colours that can be turned off, and aligned tables."""

from collections.abc import Sequence


class Style:
    """ANSI colours, or none with --no-color, the NO_COLOR variable or an output that is not a terminal."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def _paint(self, code: str, text: str) -> str:
        return f"\033[{code}m{text}\033[0m" if self.enabled else text

    def bold(self, text: str) -> str:
        return self._paint("1", text)

    def green(self, text: str) -> str:
        return self._paint("32", text)

    def red(self, text: str) -> str:
        return self._paint("31", text)


def table(
    header: Sequence[str], rows: Sequence[Sequence[str]], style: Style, words: int
) -> list[str]:
    """The first `words` columns are aligned to the left, and the numbers after them to the right."""
    widths = [max(map(len, column)) for column in zip(header, *rows, strict=True)]

    def line(cells: Sequence[str]) -> str:
        return "  ".join(
            cell.ljust(width) if index < words else cell.rjust(width)
            for index, (cell, width) in enumerate(zip(cells, widths, strict=True))
        ).rstrip()

    return [style.bold(line(header)), *map(line, rows)]


def percent(value: float) -> str:
    """Never a -0.00%."""
    return f"{round(100 * value, 2) + 0.0:.2f}%"
