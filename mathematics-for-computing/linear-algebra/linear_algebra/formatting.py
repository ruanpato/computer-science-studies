"""Text output: colours that can be turned off, aligned matrices and numbers without a "-0"."""

import numpy as np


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

    def yellow(self, text: str) -> str:
        return self._paint("33", text)

    def dim(self, text: str) -> str:
        return self._paint("2", text)


def number(value: float, digits: int = 6) -> str:
    """Fixed point with `digits` decimals, and 0 for anything that would print as -0.000000."""
    if abs(value) < 0.5 * 10.0**-digits:
        value = 0.0
    return f"{value:.{digits}f}"


def _uses_exponent(values: np.ndarray, digits: int) -> bool:
    nonzero = np.abs(values[values != 0])
    return nonzero.size > 0 and (
        float(np.max(nonzero)) >= 1e6 or float(np.min(nonzero)) < 10.0**-digits
    )


def matrix_lines(
    matrix: np.ndarray,
    right: np.ndarray | None = None,
    digits: int = 4,
    indent: int = 2,
) -> list[str]:
    """The rows of a matrix with aligned columns, and the right side after a bar when given."""
    left = np.atleast_2d(matrix)
    both = (
        left if right is None else np.hstack([left, np.reshape(right, (len(left), -1))])
    )
    exponent = _uses_exponent(both, digits)

    def cell(value: float) -> str:
        return f"{value:.{digits - 1}e}" if exponent else number(value, digits)

    cells = [[cell(v) for v in row] for row in both]
    width = max(len(text) for row in cells for text in row)
    columns = left.shape[1]
    lines = []
    for row in cells:
        text = " ".join(f"{v:>{width}}" for v in row[:columns])
        if right is not None:
            text += " | " + " ".join(f"{v:>{width}}" for v in row[columns:])
        lines.append(" " * indent + text)
    return lines


def vector_line(vector: np.ndarray, digits: int = 6) -> str:
    return "(" + ", ".join(number(float(v), digits) for v in vector) + ")"


def difference(value: float, below: float = 1e-12) -> str:
    """A relative difference in words that do not change with the last bits of rounding."""
    if value <= below:
        return f"below {below:.0e}"
    return f"{value:.1e}"
