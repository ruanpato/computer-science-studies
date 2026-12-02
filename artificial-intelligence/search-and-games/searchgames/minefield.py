"""The board of the minesweeper as a search problem: a sapper who disarms every bomb.

The board follows the minesweeper of computer-organization/mips: n x n cells, n draws of a cell for the
bombs (a cell drawn twice holds one bomb), and the number of a cell is how many of its eight neighbours
hold a bomb. Here the bombs are known, and the question is the cheapest way to disarm them all:

- state: the cell of the sapper and the set of bombs that are still live;
- actions: move up, down, left or right to a cell without a live bomb, or disarm a live bomb that is above,
  below, to the left or to the right, after which its cell is as safe as any other;
- goal: no live bomb;
- step costs: 1 per action (`steps`), or, for a move, 1 plus the live bombs around the cell entered
  (`nerves`).
"""

from __future__ import annotations

import random
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field

Place = tuple[int, int]  # the cell of the sapper and the live bombs, as a bit mask over Field.bombs

DIRECTIONS = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
COSTS = ("steps", "nerves")
SIZES = (5, 7, 9)  # the sizes of the game
LARGEST_SIZE = 20


class FieldError(ValueError):
    """A field that cannot be read or drawn; the message says what to change."""


@dataclass(frozen=True)
class Field:
    """A square field: its size, the cells that hold bombs and the cell where the sapper starts.

    Cells are numbered row by row from 0.
    """

    size: int
    bombs: tuple[int, ...]
    start: int = 0

    @classmethod
    def draw(cls, size: int, seed: int) -> Field:
        """A field drawn as the game draws it, with the top left cell kept free for the sapper."""
        if not 2 <= size <= LARGEST_SIZE:
            raise FieldError(f"a field has from 2 to {LARGEST_SIZE} rows, not {size}")
        rng = random.Random(seed)
        bombs = {rng.randrange(1, size * size) for _ in range(size)}
        return cls(size, tuple(sorted(bombs)))

    @classmethod
    def parse(cls, text: str) -> Field:
        """Reads a field: one line per row, '*' a bomb, '.' a safe cell, 'S' the start, '#' a comment."""
        rows = [
            (number, line.strip())
            for number, line in enumerate(text.splitlines(), start=1)
            if line.strip() and not line.lstrip().startswith("#")
        ]
        size = len(rows)
        if not 2 <= size <= LARGEST_SIZE:
            raise FieldError(f"a field has from 2 to {LARGEST_SIZE} rows, and this one has {size}")
        bombs, starts = [], []
        for row, (number, line) in enumerate(rows):
            if len(line) != size:
                raise FieldError(
                    f"line {number} has {len(line)} cells, but the field has {size} rows: "
                    "a field is square"
                )
            for column, mark in enumerate(line):
                cell = row * size + column
                if mark == "*":
                    bombs.append(cell)
                elif mark == "S":
                    starts.append(cell)
                elif mark != ".":
                    raise FieldError(
                        f"line {number}, column {column + 1}: {mark!r} is not a cell; "
                        "use '*' for a bomb, '.' for a safe cell and 'S' for the start"
                    )
        if len(starts) > 1:
            raise FieldError("the field has more than one start; keep one 'S'")
        if not starts and 0 in bombs:
            raise FieldError("the top left cell holds a bomb, so mark the start with 'S'")
        return cls(size, tuple(bombs), starts[0] if starts else 0)

    def around(self, cell: int) -> Iterator[int]:
        """The eight neighbours of a cell, or fewer at the edges."""
        row, column = divmod(cell, self.size)
        for r in range(max(row - 1, 0), min(row + 2, self.size)):
            for c in range(max(column - 1, 0), min(column + 2, self.size)):
                if (r, c) != (row, column):
                    yield r * self.size + c

    def distance(self, a: int, b: int) -> int:
        """The Manhattan distance between two cells."""
        (ra, ca), (rb, cb) = divmod(a, self.size), divmod(b, self.size)
        return abs(ra - rb) + abs(ca - cb)

    def number(self, cell: int, live: int | None = None) -> int:
        """The number the game shows in a cell: the bombs around it (the live ones, given their mask)."""
        around = set(self.around(cell))
        return sum(
            1
            for i, bomb in enumerate(self.bombs)
            if bomb in around and (live is None or live >> i & 1)
        )


@dataclass
class Deminer:
    """The search problem of a field, with one of the two cost models."""

    field: Field
    costs: str = "steps"
    _sides: list = field(init=False, repr=False)
    _near: list = field(init=False, repr=False)
    _index: dict = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.costs not in COSTS:
            raise FieldError(f"unknown costs {self.costs!r}; use one of: {', '.join(COSTS)}")
        size = self.field.size
        self._index = {bomb: i for i, bomb in enumerate(self.field.bombs)}
        self._sides, self._near = [], []
        for cell in range(size * size):
            row, column = divmod(cell, size)
            self._sides.append(
                [
                    (name, (row + dr) * size + column + dc)
                    for name, (dr, dc) in DIRECTIONS.items()
                    if 0 <= row + dr < size and 0 <= column + dc < size
                ]
            )
            # The bombs around each cell, as a mask: the number of the cell is how many of them are live.
            self._near.append(
                sum(1 << self._index[c] for c in self.field.around(cell) if c in self._index)
            )

    @property
    def start(self) -> Place:
        return self.field.start, (1 << len(self.field.bombs)) - 1

    def is_goal(self, state: Place) -> bool:
        return state[1] == 0

    def successors(self, state: Place) -> Iterator[tuple[str, Place, int]]:
        cell, live = state
        for name, side in self._sides[cell]:
            bomb = self._index.get(side)
            if bomb is not None and live >> bomb & 1:
                yield f"disarm {name}", (cell, live & ~(1 << bomb)), 1
            elif self.costs == "steps":
                yield name, (side, live), 1
            else:
                yield name, (side, live), 1 + (self._near[side] & live).bit_count()


# Heuristics. Each takes a field and returns a function of the state. README.md shows that the first four
# never overestimate, and that `sum` does.


def _zero(field: Field) -> Callable[[Place], int]:
    return lambda state: 0


def _count(field: Field) -> Callable[[Place], int]:
    """The live bombs: each takes one action of its own."""
    return lambda state: state[1].bit_count()


def _farthest(field: Field) -> Callable[[Place], int]:
    """The live bombs, plus the moves to the side of the farthest one."""
    steps = _steps_to_bombs(field)

    def heuristic(state: Place) -> int:
        cell, live = state
        if not live:
            return 0
        return live.bit_count() + max(steps[cell][i] for i in _bits(live))

    return heuristic


def _tree(field: Field) -> Callable[[Place], int]:
    """The live bombs, the moves to the nearest one, and a minimum spanning tree over them all."""
    steps = _steps_to_bombs(field)
    trees: dict[int, int] = {0: 0}

    def heuristic(state: Place) -> int:
        cell, live = state
        if not live:
            return 0
        if live not in trees:
            trees[live] = _spanning_tree(field, [field.bombs[i] for i in _bits(live)])
        return live.bit_count() + min(steps[cell][i] for i in _bits(live)) + trees[live]

    return heuristic


def _both(field: Field) -> Callable[[Place], int]:
    """The larger of `farthest` and `tree`."""
    farthest, tree = _farthest(field), _tree(field)
    return lambda state: max(farthest(state), tree(state))


def _sum(field: Field) -> Callable[[Place], int]:
    """The live bombs, plus the moves to each of them as if every one were reached from here.

    Not admissible: a walk that passes by several bombs is counted once for each.
    """
    steps = _steps_to_bombs(field)

    def heuristic(state: Place) -> int:
        cell, live = state
        return live.bit_count() + sum(steps[cell][i] for i in _bits(live))

    return heuristic


HEURISTICS: dict[str, Callable[[Field], Callable[[Place], int]]] = {
    "zero": _zero,
    "count": _count,
    "farthest": _farthest,
    "tree": _tree,
    "both": _both,
    "sum": _sum,
}
ADMISSIBLE = ("zero", "count", "farthest", "tree", "both")


def _steps_to_bombs(field: Field) -> list[list[int]]:
    """The fewest moves from each cell to a side of each bomb: the Manhattan distance minus one."""
    return [
        [max(field.distance(cell, bomb) - 1, 0) for bomb in field.bombs]
        for cell in range(field.size**2)
    ]


def _spanning_tree(field: Field, bombs: list[int]) -> int:
    """The weight of a minimum spanning tree over the bombs (Prim's algorithm).

    The edge between two bombs weighs the fewest moves between a side of one and a side of the other: the
    Manhattan distance minus two, and never less than zero.
    """
    if not bombs:
        return 0
    nearest = {bomb: field.distance(bombs[0], bomb) for bomb in bombs[1:]}
    total = 0
    while nearest:
        bomb = min(nearest, key=nearest.__getitem__)
        total += max(nearest.pop(bomb) - 2, 0)
        nearest = {other: min(d, field.distance(bomb, other)) for other, d in nearest.items()}
    return total


def _bits(mask: int) -> Iterator[int]:
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low
