"""Attention maps, curves and tables as lines of text."""

import math
from collections.abc import Sequence

import numpy as np

from transformer.evaluation import Score

SHADES = " ░▒▓█"
CUTS = (0.05, 0.2, 0.4, 0.7)  # the weight from which each shade after the first is used
BLOCKS = "▁▂▃▄▅▆▇█"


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

    def cyan(self, text: str) -> str:
        return self._paint("36", text)

    def dim(self, text: str) -> str:
        return self._paint("2", text)


def shade(weight: float) -> str:
    return SHADES[sum(weight >= cut for cut in CUTS)]


def legend() -> str:
    cuts = ", ".join(
        f"{mark} from {cut:.0%}" for mark, cut in zip(SHADES[1:], CUTS, strict=True)
    )
    return f"Each row shares 100% among the columns: {cuts}."


def attention_map(
    weights: np.ndarray, rows: Sequence[str], columns: Sequence[str], style: Style
) -> list[str]:
    """One line per position that looks (row), with a shade for each position that it looks at (column). The columns have
    the same names as the rows when the model looks at its own text, so they are written as numbers,
    one for every five columns, and a column is two characters wide."""
    names = max(len(name) for name in rows)
    numbers = "".join(f"{i:<10}" for i in range(0, len(columns), 5))
    lines = [style.dim(f"{'':>{names + 4}}{numbers}".rstrip())]
    for i, (name, row) in enumerate(zip(rows, weights, strict=True)):
        cells = "".join(shade(float(weight)) * 2 for weight in row)
        lines.append(
            f"{style.dim(f'{i:>3}')} {name:>{names}}{style.cyan(cells)}".rstrip()
        )
    return lines


def strongest(
    weights: np.ndarray, rows: Sequence[str], row: int, count: int = 3
) -> str:
    """The positions that one row looks at most, as text."""
    best = np.argsort(-weights[row], kind="stable")[:count]
    return ", ".join(f"{weights[row][j]:.0%} on {rows[j]!r} ({j})" for j in best)


def spark(values: Sequence[float], low: float, high: float) -> str:
    """A line of blocks between two given values, so that two lines can be compared."""
    span = (high - low) or 1.0
    return "".join(
        BLOCKS[round(min(max((value - low) / span, 0), 1) * 7)] for value in values
    )


def curve_lines(
    curve: Sequence[tuple[int, float, float]], best: int, style: Style
) -> list[str]:
    """The logarithms of the two losses as lines of blocks on the same scale, and the first, the best and the last point."""
    train, held = ([math.log(point[i]) for point in curve] for i in (1, 2))
    low, high = min(train + held), max(train + held)
    lines = [
        f"training    {style.cyan(spark(train, low, high))}",
        f"validation  {style.green(spark(held, low, high))}",
    ]
    for step, a, b in dict.fromkeys(
        (curve[0], *(p for p in curve if p[0] == best), curve[-1])
    ):
        kept = "   kept" if step == best else ""
        lines.append(f"step {step:>6,}   training {a:.4f}   validation {b:.4f}{kept}")
    return lines


def score_table(rows: Sequence[tuple[str, str, Score]], style: Style) -> list[str]:
    """Models beside each other. The perplexity compares models with the same tokens; the bits compare all of them."""
    head = f"{'model':<22}{'tokens':<24}{'perplexity':>11}{'bits per character':>20}"
    return [
        style.bold(head),
        *(
            f"{model:<22}{tokens:<24}{found.perplexity:>11.2f}{found.bits_per_character:>20.3f}"
            for model, tokens, found in rows
        ),
    ]
