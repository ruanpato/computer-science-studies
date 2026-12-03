"""Colours that can be turned off, and tables with aligned columns."""

import re
from collections.abc import Sequence

_ANSI = re.compile(r"\033\[\d+m")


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

    def dim(self, text: str) -> str:
        return self._paint("2", text)


def table(header: Sequence[str], rows: Sequence[Sequence[str]]) -> list[str]:
    """The first column to the left and the others to the right, two spaces apart."""
    everything = [header, *rows]
    widths = [
        max(len(_ANSI.sub("", row[k])) for row in everything)
        for k in range(len(header))
    ]
    lines = []
    for row in everything:
        cells = [
            f"{cell:<{width}}" if k == 0 else f"{cell:>{width}}"
            for k, (cell, width) in enumerate(zip(row, widths, strict=True))
        ]
        lines.append("  ".join(cells).rstrip())
    return lines


def percent(rate: float) -> str:
    return "none" if rate == float("inf") else f"{100 * rate:.1f}%"
