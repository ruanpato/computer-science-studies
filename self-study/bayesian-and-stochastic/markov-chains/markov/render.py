"""Tables and bars as lines of ASCII text."""

from collections.abc import Sequence

import numpy as np

from markov.chain import Chain
from markov.compare import LIMIT, Comparison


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


def number(value: float) -> str:
    """Five significant digits, and 0 for what is only rounding."""
    if abs(value) < 1e-12:
        return "0"
    return f"{value:.5g}" if abs(value) >= 1e-4 else f"{value:.2e}"


def table(
    header: Sequence[str], rows: Sequence[Sequence[str]], style: Style
) -> list[str]:
    """Aligned columns: the first one to the left, the others to the right."""
    widths = [
        max(len(str(row[k])) for row in [header, *rows]) for k in range(len(header))
    ]

    def line(cells: Sequence[str]) -> str:
        first = f"{cells[0]:<{widths[0]}}"
        rest = (f"{c:>{w}}" for c, w in zip(cells[1:], widths[1:], strict=True))
        return "  ".join([first, *rest]).rstrip()

    return [style.bold(line(header)), *(line(row) for row in rows)]


def comparison_table(comparisons: Sequence[Comparison], style: Style) -> list[str]:
    """Exact and simulated values, and how many standard errors apart they are."""
    rows = [
        (
            one.name,
            number(one.exact),
            number(one.simulated),
            number(one.error),
            f"{one.distance:.2f}",
        )
        for one in comparisons
    ]
    header = ("", "exact", "simulated", "std. error", "apart")
    lines = table(header, rows, style)
    wrong = [one.name for one in comparisons if not one.agrees]
    if wrong:
        lines.append(
            style.red(f"More than {LIMIT} standard errors apart: {', '.join(wrong)}.")
        )
    else:
        lines.append(style.green(f"All within {LIMIT} standard errors."))
    return lines


def matrix_table(chain: Chain, style: Style) -> list[str]:
    rows = [
        (state, *(number(value) for value in row))
        for state, row in zip(chain.states, chain.transition, strict=True)
    ]
    return table(("from \\ to", *chain.states), rows, style)


def bars(
    labels: Sequence[str],
    values: Sequence[float],
    marks: Sequence[float] | None = None,
    width: int = 40,
) -> list[str]:
    """One bar of '#' per value. With marks, a '|' on each bar says where the exact value is."""
    top = max([*values, *(marks if marks is not None else []), 1e-300])
    name = max(map(len, labels))
    lines = []
    for k, (label, value) in enumerate(zip(labels, values, strict=True)):
        cells = list(f"{'#' * round(value / top * width):<{width + 1}}")
        if marks is not None:
            cells[round(marks[k] / top * width)] = "|"
        lines.append(f"{label:>{name}}  {''.join(cells)}".rstrip())
    return lines


def strip(path: np.ndarray, states: Sequence[str], width: int = 60) -> str:
    """The first states of a trajectory, one letter each, or one digit when two states share the letter."""
    letters = [state[0] for state in states]
    if len(set(letters)) < len(letters):
        letters = [str(i) for i in range(len(states))]
    shown = "".join(letters[i] for i in path[:width])
    return shown + ("..." if len(path) > width else "")
