"""Tries every choice of regions."""

from itertools import combinations


def solve(text: str) -> str:
    out = ""
    numbers = iter(map(int, text.split()))
    for regions in numbers:
        bridges = next(numbers)
        ends = [next(numbers) for _ in range(2 * bridges)]
        found = any(
            sum(ends.count(region) for region in chosen) == bridges
            for size in range(regions + 1)
            for chosen in combinations(range(1, regions + 1), size)
        )
        out += "S\n" if found else "N\n"
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(5):
        regions = rng.randint(2, 7)
        pairs = list(combinations(range(1, regions + 1), 2))
        bridges = rng.sample(pairs, rng.randint(1, len(pairs)))
        out += f"{regions} {len(bridges)}\n"
        out += "".join(f"{a} {b}\n" for a, b in bridges)
    return out
