"""Pictures made of letters: groups in the plane, and the 8 by 8 digits."""

from collections.abc import Sequence

import numpy as np

SHADES = " .:-=+*#%@"


def scatter(
    X: np.ndarray,
    labels: np.ndarray,
    centres: np.ndarray,
    columns: int = 64,
    rows: int = 20,
) -> list[str]:
    """The samples as the small letter of their group (a, b, c, ...) and the centres as the capital one. When two
    samples fall in one cell the later one is drawn, and a centre is drawn over any sample."""
    low, high = X.min(axis=0), X.max(axis=0)
    size = np.where(high > low, high - low, 1.0)

    def cells(points: np.ndarray) -> np.ndarray:
        share = np.clip((points - low) / size, 0.0, 1.0)
        return np.column_stack(
            [
                np.round((1 - share[:, 1]) * (rows - 1)),
                np.round(share[:, 0] * (columns - 1)),
            ]
        ).astype(int)

    canvas = np.full((rows, columns), " ")
    for (row, column), label in zip(cells(X), labels, strict=True):
        canvas[row, column] = chr(ord("a") + label)
    for k, (row, column) in enumerate(cells(centres)):
        canvas[row, column] = chr(ord("A") + k)
    return ["|" + "".join(line) + "|" for line in canvas]


def digit(values: np.ndarray) -> list[str]:
    """An 8 by 8 digit with values from 0 to 16, two letters per pixel."""
    shades = np.clip(np.round(values / 16 * (len(SHADES) - 1)), 0, len(SHADES) - 1)
    return ["".join(SHADES[int(v)] * 2 for v in line) for line in shades.reshape(8, 8)]


def side_by_side(pictures: Sequence[list[str]], titles: Sequence[str]) -> list[str]:
    """Pictures of the same height next to each other, each one under its title."""
    width = max(max(len(line) for line in p) for p in pictures) + 2
    head = "".join(f"{title:<{width}}" for title in titles).rstrip()
    return [
        head,
        *(
            "".join(f"{line:<{width}}" for line in lines).rstrip()
            for lines in zip(*pictures, strict=True)
        ),
    ]
