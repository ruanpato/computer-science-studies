"""The village drawn with letters: the two sides, the road between them and the samples that hold it."""

from collections.abc import Callable

import numpy as np

from svm import siblings  # noqa: F401  (puts classifiers on the path)

from classifiers.cli import Style  # isort: skip

COLUMNS, ROWS = 72, 24
LEGEND = (
    "g goose, t tomato plant; a capital letter is a support vector. '=' the middle of the road, where f = 0; ':' the\n"
    "road, where f is between -1 and 1."
)


def window(X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """A rectangle with every sample, with some room around them."""
    low, high = X.min(axis=0), X.max(axis=0)
    room = np.maximum(0.06 * (high - low), 0.25)
    return low - room, high + room


def centres(
    low: np.ndarray, high: np.ndarray, columns: int = COLUMNS, rows: int = ROWS
) -> np.ndarray:
    """The centres of the cells of the picture, the row farthest north first."""
    x = low[0] + (np.arange(columns) + 0.5) * (high[0] - low[0]) / columns
    y = high[1] - (np.arange(rows) + 0.5) * (high[1] - low[1]) / rows
    return np.column_stack([np.tile(x, rows), np.repeat(y, columns)])


def picture(
    decide: Callable[[np.ndarray], np.ndarray],
    X: np.ndarray,
    y: np.ndarray,
    support: np.ndarray,
    columns: int = COLUMNS,
    rows: int = ROWS,
) -> list[str]:
    """The lines of the picture. y has 0 for a goose and 1 for a tomato plant. Of two samples in one cell the later one
    is drawn, and a support vector goes over the others."""
    low, high = window(X)
    f = decide(centres(low, high, columns, rows)).reshape(rows, columns)
    canvas = np.where(np.abs(f) < 1.0, ":", " ")
    side = f > 0
    middle = np.zeros_like(side)
    middle[:, :-1] |= side[:, :-1] != side[:, 1:]
    middle[:-1] |= side[:-1] != side[1:]
    canvas[middle] = "="
    share = (X - low) / (high - low)
    column = np.minimum((share[:, 0] * columns).astype(int), columns - 1)
    row = np.minimum(((1.0 - share[:, 1]) * rows).astype(int), rows - 1)
    held = np.isin(np.arange(len(X)), support)
    for letters, chosen in (("gt", ~held), ("GT", held)):
        for i in np.flatnonzero(chosen):
            canvas[row[i], column[i]] = letters[int(y[i])]
    return ["|" + "".join(line) + "|" for line in canvas]


def paint(lines: list[str], style: Style) -> list[str]:
    if not style.enabled:
        return lines
    colours = {
        "g": style.green,
        "t": style.red,
        "G": lambda c: style.bold(style.green(c)),
        "T": lambda c: style.bold(style.red(c)),
        ":": style.dim,
        "=": style.bold,
    }
    return [
        "".join(colours[c](c) if c in colours else c for c in line) for line in lines
    ]
