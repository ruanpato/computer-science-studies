"""Buys one ticket at a time for everyone, and sees where they can be."""

from itertools import count


def solve(text: str) -> str:
    (campi, _), *lines = [list(map(int, line.split())) for line in text.splitlines()]
    reached = {1}
    for tickets in count():
        if campi in reached:
            return f"{tickets}\n"
        stops = [set(line[1:]) for line in lines]
        reached = reached.union(*(line for line in stops if line & reached))
    raise AssertionError


def generate(rng) -> str:
    """Lines that together join every campus: each one starts at a campus of those before it."""
    campi = rng.randint(2, 16)
    left = rng.sample(range(2, campi + 1), campi - 1)
    joined, lines = [1], []
    while left:
        size = min(len(left), rng.randint(1, 3))
        line = [rng.choice(joined), *left[:size]]
        joined, left = joined + left[:size], left[size:]
        lines.append(rng.sample(line, len(line)))
    for _ in range(rng.randint(0, 2)):
        lines.append(rng.sample(joined, rng.randint(2, min(campi, 4))))
    rows = [f"{len(line)} {' '.join(map(str, line))}\n" for line in lines]
    return f"{campi} {len(rows)}\n" + "".join(rows)
