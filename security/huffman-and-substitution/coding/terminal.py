"""What the commands share to print: colours, names of bytes and percentages."""

import os
import sys
from typing import TextIO


class Style:
    """ANSI colours, or none with --no-color, the NO_COLOR variable or an output that is not a terminal."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    @classmethod
    def choose(cls, no_color: bool, out: TextIO | None = None) -> "Style":
        stream = sys.stdout if out is None else out
        return cls(not no_color and not os.environ.get("NO_COLOR") and stream.isatty())

    def _paint(self, code: str, text: str) -> str:
        return f"\033[{code}m{text}\033[0m" if self.enabled else text

    def bold(self, text: str) -> str:
        return self._paint("1", text)

    def green(self, text: str) -> str:
        return self._paint("32", text)

    def red(self, text: str) -> str:
        return self._paint("31", text)

    def cyan(self, text: str) -> str:
        return self._paint("36", text)

    def dim(self, text: str) -> str:
        return self._paint("2", text)


NAMES = {0x09: "tab", 0x0A: "newline", 0x0D: "return", 0x20: "space"}


def symbol_name(symbol: int) -> str:
    """A byte as it can be printed: space, 'a' or 0xC3."""
    if symbol in NAMES:
        return NAMES[symbol]
    return f"'{chr(symbol)}'" if 0x21 <= symbol <= 0x7E else f"0x{symbol:02X}"


def percent(part: int, whole: int) -> str:
    return f"{100 * part / whole:.1f}%" if whole else "-"


def bar(share: float, width: int = 24) -> str:
    """A horizontal bar for a share from 0 to 1."""
    return "█" * round(share * width)
