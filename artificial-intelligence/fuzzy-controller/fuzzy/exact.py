"""The output curve as straight pieces, and its centroid without sampling.

The sets are trapezoids, so the curve is made of straight lines. Between two neighbouring corners each
clipped set is one line; the curve is the highest of them, and changes line only where two of them cross.
With fractions in, every number here is exact.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from itertools import pairwise
from numbers import Real

from fuzzy.model import FuzzySet, Variable


@dataclass(frozen=True)
class Piece:
    """The line from (start, first) to (end, last)."""

    start: Real
    end: Real
    first: Real
    last: Real

    @property
    def area(self) -> Real:
        return (self.end - self.start) * (self.first + self.last) / 2

    @property
    def moment(self) -> Real:
        """The integral of y times the height."""
        width = self.end - self.start
        left = self.first * (2 * self.start + self.end)
        right = self.last * (self.start + 2 * self.end)
        return width * (left + right) / 6


def _clipped(item: FuzzySet, height: Real, y: Real) -> Real:
    return min(height, item.degree(y))


def _line(item: FuzzySet, height: Real, start: Real, end: Real) -> tuple[Real, Real]:
    """The heights of a clipped set at both ends of an interval where it is a straight line.

    They come from two points inside, because a set with a vertical side has another value at the end itself.
    """
    third = (end - start) / 3
    one, two = _clipped(item, height, start + third), _clipped(item, height, end - third)
    return 2 * one - two, 2 * two - one


def pieces(output: Variable, heights: Mapping[str, Real]) -> list[Piece]:
    """The curve of the output sets clipped at their heights, from one end of the universe to the other."""
    active = [(item, heights[item.name]) for item in output.sets if heights[item.name] > 0]
    cuts = set(output.corners())
    for item, height in active:
        a, b, c, d = item.corners
        cuts |= {
            a + height * (b - a),
            d - height * (d - c),
        }  # where the clipped top starts and ends
    cuts = sorted(cuts)
    found: list[Piece] = []
    for start, end in pairwise(cuts):
        lines = [_line(item, height, start, end) for item, height in active] or [(0, 0)]
        inner = {start, end}
        for i, (p, q) in enumerate(lines):
            for r, s in lines[:i]:
                before, after = p - r, q - s
                if before * after < 0:  # the lines cross inside the interval
                    inner.add(start + (end - start) * before / (before - after))
        inner = sorted(inner)
        for left, right in pairwise(inner):
            at = [
                tuple(p + (q - p) * (y - start) / (end - start) for y in (left, right))
                for p, q in lines
            ]
            first, last = max(at, key=sum)  # lines that do not cross: the highest in the middle
            _append(found, Piece(left, right, first, last))
    return found


def _append(found: list[Piece], piece: Piece) -> None:
    """Adds a piece, or makes the last one longer when both are on the same line."""
    if found and found[-1].last == piece.first:
        last = found[-1]
        slope = (last.last - last.first) / (last.end - last.start)
        if slope == (piece.last - piece.first) / (piece.end - piece.start):
            found[-1] = Piece(last.start, piece.end, last.first, piece.last)
            return
    found.append(piece)


def centroid(curve: list[Piece]) -> Real | None:
    """The centre of gravity of the curve, or None when its area is zero."""
    area = sum((piece.area for piece in curve), Fraction(0))
    return sum((piece.moment for piece in curve), Fraction(0)) / area if area else None
