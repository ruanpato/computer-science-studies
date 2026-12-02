"""Tables, strips and the trellis as lines of ASCII text."""

from collections.abc import Sequence

import numpy as np

from hmm.decoding import Decoded
from hmm.model import Model


class Style:
    """ANSI colours, or none with --no-color, the NO_COLOR variable or an output that is not a terminal."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def _paint(self, code: str, text: str) -> str:
        return f"\033[{code}m{text}\033[0m" if self.enabled else text

    def bold(self, text: str) -> str:
        return self._paint("1", text)

    def green(self, text: str) -> str:
        return self._paint("1;32", text)

    def red(self, text: str) -> str:
        return self._paint("31", text)

    def dim(self, text: str) -> str:
        return self._paint("2", text)


def number(value: float) -> str:
    return f"{value:.4g}" if value >= 1e-4 or value == 0 else f"{value:.2e}"


def position_table(
    model: Model,
    observations: np.ndarray,
    columns: Sequence[tuple[str, np.ndarray]],
    style: Style,
    marks: np.ndarray | None = None,
) -> list[str]:
    """One row per position and, for each quantity, one column per state; marks[t] is the state to highlight."""
    widths = [max(10, len(state) + 2) for state in model.states]
    symbol_width = max(8, *(len(symbol) + 2 for symbol in model.symbols))
    title = " " * (4 + symbol_width)
    header = f"{'t':>3} " + f"{'sees':<{symbol_width}}"
    for name, _ in columns:
        title += f"  {name:^{sum(widths)}}"
        header += "  " + "".join(
            f"{state:>{width}}"
            for state, width in zip(model.states, widths, strict=True)
        )
    lines = [style.bold(title.rstrip()), style.bold(header)]
    for t, symbol in enumerate(observations):
        line = f"{t + 1:>3} {model.symbols[symbol]:<{symbol_width}}"
        for _, values in columns:
            line += "  "
            for i, width in enumerate(widths):
                cell = f"{number(values[t, i]):>{width}}"
                chosen = marks is not None and marks[t] == i
                line += style.green(cell) if chosen else cell
        lines.append(line)
    return lines


def initials(names: Sequence[str]) -> list[str]:
    """One letter for each name: the first one, in upper case, or its number when two names share it."""
    letters = [name[0].upper() for name in names]
    if len(set(letters)) == len(letters):
        return letters
    return [str(i) for i in range(len(names))]


def strips(
    rows: Sequence[tuple[str, Sequence[str]]], style: Style, width: int = 60
) -> list[str]:
    """Aligned rows of one character per position, cut in blocks of `width` positions."""
    longest = max(len(name) for name, _ in rows)
    length = len(rows[0][1])
    lines: list[str] = []
    for start in range(0, length, width):
        if start:
            lines.append("")
        for name, cells in rows:
            lines.append(
                f"{style.bold(f'{name:<{longest}}')}  {''.join(cells[start : start + width])}"
            )
    return lines


def model_tables(model: Model, style: Style) -> list[str]:
    """The three tables of a model, one row per state."""
    name = max(len(state) for state in model.states)
    state_widths = [max(9, len(state) + 2) for state in model.states]
    symbol_widths = [max(9, len(symbol) + 2) for symbol in model.symbols]
    header = f"{'':<{name}}{'initial':>9}  | "
    header += "".join(
        f"{state:>{w}}" for state, w in zip(model.states, state_widths, strict=True)
    )
    header += "  | " + "".join(
        f"{symbol:>{w}}" for symbol, w in zip(model.symbols, symbol_widths, strict=True)
    )
    lines = [style.bold(header)]
    for i, state in enumerate(model.states):
        line = f"{state:<{name}}{model.initial[i]:>9.4f}  | "
        line += "".join(
            f"{p:>{w}.4f}"
            for p, w in zip(model.transition[i], state_widths, strict=True)
        )
        line += "  | " + "".join(
            f"{p:>{w}.4f}"
            for p, w in zip(model.emission[i], symbol_widths, strict=True)
        )
        lines.append(line)
    return lines


CELL = 10


def trellis(
    model: Model,
    observations: np.ndarray,
    decoded: Decoded,
    style: Style,
    upto: int | None = None,
    show_path: bool = True,
) -> list[str]:
    """The trellis of Viterbi up to a position: delta at each node and the edge each node kept.

    With show_path, the best path has its nodes in brackets and its edges drawn with '='.
    """
    n = len(model.states)
    length = len(observations) if upto is None else upto
    gap = 2 * (n - 1) + 3
    label = max(len(state) for state in model.states) + 2
    width = label + length * CELL + (length - 1) * gap
    canvas = [[" "] * width for _ in range(2 * n - 1)]
    on_path = [[False] * width for _ in range(2 * n - 1)]
    path = decoded.path

    def put(y: int, x: int, char: str, best: bool) -> None:
        crossing = {canvas[y][x], char} == {"/", "\\"} and not best
        canvas[y][x] = "X" if crossing else char
        on_path[y][x] = on_path[y][x] or best

    def edge(t: int, i: int, j: int, best: bool) -> None:
        left = label + t * CELL + (t - 1) * gap
        rise = max(0, 2 * abs(i - j) - 1)
        bend = (gap - rise) // 2
        flat = "=" if best else "-"
        for x in range(bend):
            put(2 * i, left + x, flat, best)
        for step in range(rise):
            down = j > i
            y = 2 * i + (step + 1 if down else -step - 1)
            put(y, left + bend + step, "\\" if down else "/", best)
        for x in range(bend + rise, gap):
            put(2 * j, left + x, flat, best)

    for best in (False, True):
        for t in range(1, length):
            for j in range(n):
                i = decoded.previous[t, j]
                chosen = show_path and path[t] == j
                if chosen == best and decoded.log_delta[t, j] > -np.inf:
                    edge(t, int(i), j, best)
    for t in range(length):
        left = label + t * (CELL + gap)
        for i in range(n):
            chosen = show_path and path[t] == i
            text = number(float(np.exp(decoded.log_delta[t, i])))
            text = f"[{text}]" if chosen else text
            for x, char in enumerate(f"{text:^{CELL}}"):
                put(2 * i, left + x, char, chosen)
    for i, state in enumerate(model.states):
        for x, char in enumerate(state):
            put(2 * i, x, char, False)

    header = " " * label
    sees = " " * label
    for t in range(length):
        space = " " * (gap if t < length - 1 else 0)
        header += f"{f't = {t + 1}':^{CELL}}" + space
        sees += f"{model.symbols[observations[t]]:^{CELL}}" + space
    lines = [style.bold(header.rstrip()), style.bold(sees.rstrip())]
    for chars, flags in zip(canvas, on_path, strict=True):
        line, run, flag = "", "", False
        for char, best in zip([*chars, ""], [*flags, None], strict=True):
            if best != flag:
                line += style.green(run) if flag else run
                run, flag = "", bool(best)
            run += char
        lines.append(line.rstrip())
    return lines


def history_chart(
    history: Sequence[float], style: Style, rows: int = 12, width: int = 40
) -> list[str]:
    """The log-likelihood at some iterations, with a bar from the value after one update to the last one.

    The first update leaves the random tables and gains much more than all the others, so it gets no bar."""
    last = len(history) - 1
    wanted = np.unique(np.round(np.geomspace(1, last + 1, rows)).astype(int) - 1)
    low, high = history[min(1, last)], history[-1]
    lines = [style.bold(f"{'iteration':>9}  {'ln P(data)':>14}  {'gain':>12}")]
    for iteration in wanted:
        value = history[iteration]
        gain = value - history[iteration - 1] if iteration else 0.0
        bar = round((value - low) / (high - low) * width) if high > low else 0
        shown = f"{gain:>12.6f}" if iteration else f"{'':>12}"
        lines.append(f"{iteration:>9}  {value:>14.6f}  {shown}  {'#' * bar}".rstrip())
    return lines
