"""The text format of the examples: one row per line, numbers separated by spaces, `|` before the right side.

    # A comment line; the first comment lines are the description of the file.
    0 1 4 | 13     # a comment after a row
    2 1 3 | 19

A file without `|` holds a matrix only. Rows must all have the same number of entries.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np


class MatrixFileError(ValueError):
    """The file cannot be read as a matrix; the message names the line."""


@dataclass(frozen=True)
class MatrixFile:
    matrix: np.ndarray
    right_side: np.ndarray | None
    description: tuple[str, ...]


def _numbers(text: str, path: str, line: int) -> list[float]:
    values = []
    for word in text.split():
        try:
            values.append(float(word))
        except ValueError:
            raise MatrixFileError(
                f"{path}, line {line}: '{word}' is not a number. Write numbers such as 2, -0.5 or 1e-3, "
                "separated by spaces."
            ) from None
    return values


def parse_matrix_text(text: str, path: str = "<text>") -> MatrixFile:
    rows: list[list[float]] = []
    sides: list[list[float]] = []
    description: list[str] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        content, _, comment = raw.partition("#")
        if not content.strip():
            if comment.strip() and not rows:
                description.append(comment.strip())
            continue
        left, bar, right = content.partition("|")
        row = _numbers(left, path, number)
        side = _numbers(right, path, number) if bar else []
        if rows and len(row) != len(rows[0]):
            raise MatrixFileError(
                f"{path}, line {number}: this row has {len(row)} entries, the first row has {len(rows[0])}."
            )
        if rows and bool(bar) != bool(sides):
            raise MatrixFileError(
                f"{path}, line {number}: either every row has a right side after '|', or none has."
            )
        if bar and (not side or (sides and len(side) != len(sides[0]))):
            raise MatrixFileError(
                f"{path}, line {number}: the right side after '|' must have the same number of "
                "entries on every row, at least one."
            )
        rows.append(row)
        if bar:
            sides.append(side)
    if not rows or not rows[0]:
        raise MatrixFileError(
            f"{path}: no matrix found; write one row of numbers per line."
        )
    right_side = None
    if sides:
        right_side = np.array(sides)
        if right_side.shape[1] == 1:
            right_side = right_side[:, 0]
    return MatrixFile(np.array(rows), right_side, tuple(description))


def read_matrix_file(path: str | Path) -> MatrixFile:
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as error:
        raise MatrixFileError(
            f"cannot read {path}: {error.strerror}. The examples are in the examples/ folder."
        ) from None
    return parse_matrix_text(text, str(path))
