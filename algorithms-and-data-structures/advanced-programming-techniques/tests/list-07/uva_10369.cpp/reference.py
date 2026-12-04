"""Tries every distance between two outposts and every choice of the outposts that get a satellite channel."""

from itertools import combinations
from math import dist


def joined(outposts: list, reach: float, channels: tuple) -> bool:
    group = {0}
    while True:
        more = {
            b
            for b in range(len(outposts))
            for a in group
            if dist(outposts[a], outposts[b]) <= reach or {a, b} <= set(channels)
        }
        if more == group:
            return len(group) == len(outposts)
        group = more


def solve(text: str) -> str:
    out = ""
    numbers = iter(map(int, text.split()))
    for _ in range(next(numbers)):
        channels, size = next(numbers), next(numbers)
        outposts = [(next(numbers), next(numbers)) for _ in range(size)]
        choices = list(combinations(range(size), channels))
        for reach in sorted({dist(a, b) for a, b in combinations(outposts, 2)}):
            if any(joined(outposts, reach, choice) for choice in choices):
                out += f"{reach:.2f}\n"
                break
    return out


def generate(rng) -> str:
    cases = []
    for _ in range(4):
        size, limit = rng.randint(2, 6), rng.choice([3, 10000])
        lines = [
            f"{rng.randint(0, limit)} {rng.randint(0, limit)}\n" for _ in range(size)
        ]
        cases.append(f"{rng.randint(1, size - 1)} {size}\n" + "".join(lines))
    return f"{len(cases)}\n" + "".join(cases)


def largest(rng) -> str:
    cases = []
    for _ in range(10):
        lines = [
            f"{rng.randint(0, 10000)} {rng.randint(0, 10000)}\n" for _ in range(500)
        ]
        cases.append("1 500\n" + "".join(lines))
    return "10\n" + "".join(cases)
