"""Colours, tables and pictures of towers of blocks."""

from __future__ import annotations

import os
from collections.abc import Iterable, Sequence
from itertools import pairwise
from typing import ClassVar, TextIO

from strips.model import Domain, Fact, Problem, State

PAGE = 98


class Palette:
    """ANSI colours, or none at all when `enabled` is false."""

    CODES: ClassVar[dict[str, str]] = {
        "bold": "1",
        "dim": "2",
        "bad": "31",
        "good": "32",
        "warm": "33",
        "head": "36",
    }

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def paint(self, style: str, text: str) -> str:
        return f"\033[{self.CODES[style]}m{text}\033[0m" if self.enabled else text


def wants_color(no_color: bool, stream: TextIO) -> bool:
    """Colours only on a terminal, and never with --no-color or the NO_COLOR variable."""
    return not no_color and not os.environ.get("NO_COLOR") and stream.isatty()


def table(headers: Sequence[str], rows: Sequence[Sequence[object]], align: str, p: Palette) -> str:
    """Aligned columns: `align` has one letter per column, < for left and > for right."""
    cells = [[str(cell) for cell in row] for row in rows]
    widths = [max([len(h)] + [len(row[i]) for row in cells]) for i, h in enumerate(headers)]

    def line(values: Sequence[str]) -> str:
        padded = [
            value.ljust(width) if side == "<" else value.rjust(width)
            for value, width, side in zip(values, widths, align, strict=True)
        ]
        return "  " + "  ".join(padded).rstrip()

    return "\n".join([p.paint("head", line(headers)), *map(line, cells)])


# Towers


def has_towers(domain: Domain) -> bool:
    """Whether the domain speaks of on(x, y), on-table(x) and holding(x), which is what a picture needs."""
    sizes = {p.name: len(p.parameters) for p in domain.predicates}
    return all(sizes.get(name) == n for name, n in (("on", 2), ("on-table", 1), ("holding", 1)))


def towers(state: Iterable[Fact]) -> dict[str, list[str]]:
    """The blocks from the bottom to the top, by the block that is on the table."""
    above = {fact.arguments[1]: fact.arguments[0] for fact in state if fact.predicate == "on"}
    found = {}
    for fact in state:
        if fact.predicate == "on-table":
            tower = [fact.arguments[0]]
            while tower[-1] in above and len(tower) <= len(above):
                tower.append(above[tower[-1]])
            found[tower[0]] = tower
    return found


def held(state: Iterable[Fact]) -> str | None:
    return next((fact.arguments[0] for fact in state if fact.predicate == "holding"), None)


def picture(objects: Sequence[str], state: State, over: str | None, height: int) -> list[str]:
    """Lines of the same width: the hand, `height` rows of blocks and the table.

    Each block has its own place on the table, and a tower stands on the place of its lowest block. `over` is the
    place that the hand is over.
    """
    size = max(map(len, objects)) + 2
    standing, block = towers(state), held(state)

    def row(cells: Iterable[str]) -> str:
        return " ".join(cell.center(size) for cell in cells)

    lines = [row(f"<{block}>" if block and name == over else "" for name in objects)]
    for level in range(height - 1, -1, -1):
        lines.append(
            row(
                f"[{standing[name][level]}]" if len(standing.get(name, ())) > level else ""
                for name in objects
            )
        )
    return [*lines, "-" * len(lines[0])]


def place_of(state: Iterable[Fact], block: str) -> str | None:
    return next((base for base, tower in towers(state).items() if block in tower), None)


def film(problem: Problem, states: Sequence[State]) -> list[list[str]]:
    """One picture per state. A held block hangs over the place that it was taken from."""
    height = max((len(tower) for state in states for tower in towers(state).values()), default=0)
    over, pictures = None, []
    for i, state in enumerate(states):
        block = held(state)
        if block and i:
            over = place_of(states[i - 1], block) or over
        pictures.append(picture(problem.objects, state, over or block, height))
    return pictures


def moving(problem: Problem, states: Sequence[State]) -> list[tuple[int, list[str]]]:
    """The film with one more picture before a block is put down, where the hand is over its new place."""
    pictures = film(problem, states)
    height = len(pictures[0]) - 2
    frames = [(0, pictures[0])]
    for i, (before, after) in enumerate(pairwise(states), 1):
        block = held(before)
        place = place_of(after, block) if block else None
        if place:
            frames.append((i, picture(problem.objects, before, place, height)))
        frames.append((i, pictures[i]))
    return frames


def strip(pictures: Sequence[list[str]], captions: Sequence[str], width: int = PAGE) -> str:
    """Pictures beside each other, in as many rows as the page needs, each under its caption."""
    size = max(len(pictures[0][0]), *map(len, captions))
    each = max(1, (width - 2 + 3) // (size + 3))
    blocks = []
    for i in range(0, len(pictures), each):
        chunk = [
            [caption, *lines]
            for caption, lines in zip(captions[i : i + each], pictures[i : i + each], strict=True)
        ]
        rows = [
            "  " + "   ".join(part.ljust(size) for part in row) for row in zip(*chunk, strict=True)
        ]
        # Rows above every tower of this group would be empty.
        blocks.append("\n".join(row.rstrip() for row in rows if row.strip()))
    return "\n\n".join(blocks)
