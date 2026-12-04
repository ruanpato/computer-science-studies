"""Turns the barriers in every possible way and keeps the ponds that the machine can sweep."""

from functools import cache
from itertools import product


def sweeps(n: int, barriers: str) -> bool:
    """Whether the machine goes from the top left cell to the bottom left one through every cell."""
    rows, columns = 2 * n, 2 * n + 1
    walls = set()  # Pairs of cells with a barrier between them
    for i in range(1, rows):
        for j in range(1, n + 1):
            a, b = i, 2 * j - i % 2
            if barriers[(i - 1) * n + j - 1] == "V":
                walls |= {((a - 1, b - 1), (a - 1, b)), ((a, b - 1), (a, b))}
            else:
                walls |= {((a - 1, b - 1), (a, b - 1)), ((a - 1, b), (a, b))}
    cell, path = (0, 0), []
    while cell:
        path.append(cell)
        i, j = cell
        options = [
            (x, y)
            for x, y in ((i, j + 1), (i + 1, j), (i, j - 1), (i - 1, j))
            if 0 <= x < rows
            and 0 <= y < columns
            and not walls & {(cell, (x, y)), ((x, y), cell)}
            and (x, y) not in path
        ]
        # A cell has at most two open sides, and the corners have one
        cell = options[0] if options else None
    return len(path) == rows * columns and path[-1] == (rows - 1, 0)


@cache
def ponds(n: int) -> list[str]:
    options = map("".join, product("HV", repeat=n * (2 * n - 1)))
    return [barriers for barriers in options if sweeps(n, barriers)]


def solve(text: str) -> str:
    out = ""
    words = iter(text.split())
    for word in words:
        n = int(word)
        barriers = "".join(next(words) for _ in range(2 * n - 1))
        turns = min(
            sum(a != b for a, b in zip(barriers, pond, strict=True))
            for pond in ponds(n)
        )
        out += f"{turns}\n"
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(4):
        n = rng.choice([1, 2, 2, 3, 3])
        chance = rng.random()
        out += f"{n}\n"
        for _ in range(2 * n - 1):
            out += "".join("HV"[rng.random() < chance] for _ in range(n)) + "\n"
    return out


def largest(rng) -> str:
    lines = ["".join(rng.choice("HV") for _ in range(300)) for _ in range(599)]
    return "300\n" + "\n".join(lines) + "\n"
