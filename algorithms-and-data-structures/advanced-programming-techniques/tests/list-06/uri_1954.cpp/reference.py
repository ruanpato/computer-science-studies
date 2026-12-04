"""Finds who descends from whom, groups the species, and walks every path between two of them."""


def solve(text: str) -> str:
    numbers = list(map(int, text.split()))
    size, _, start, end = numbers[:4]
    arcs = set(zip(numbers[4::2], numbers[5::2], strict=True))
    reach = {v: {v} for v in range(1, size + 1)}
    for _ in range(size):
        for a, b in arcs:
            reach[a] |= reach[b]
    species = {
        v: frozenset(w for w in reach[v] if v in reach[w]) for v in range(1, size + 1)
    }
    steps = {(species[a], species[b]) for a, b in arcs if species[a] != species[b]}

    def paths(group: frozenset) -> int:
        if group == species[end]:
            return 1
        return sum(paths(b) for a, b in steps if a == group)

    return f"{paths(species[start])}\n"


def generate(rng) -> str:
    size = rng.randint(1, 9)
    arcs = []
    for _ in range(rng.randint(0, 3 * size)):
        a, b = sorted(rng.randint(1, size) for _ in range(2))
        arcs.append((b, a) if rng.random() < 0.15 else (a, b))
    names = rng.sample(range(1, size + 1), size)
    start, end = names[0], names[rng.choice([-1, size // 2])]
    lines = [f"{names[a - 1]} {names[b - 1]}\n" for a, b in arcs]
    return f"{size} {len(arcs)} {start} {end}\n" + "".join(lines)


def largest(rng) -> str:
    """A long chain, which is the deepest search, and arcs that mostly go forward."""
    size = 100_000
    lines = [f"{v} {v + 1}\n" for v in range(1, size)]
    while len(lines) < 1_000_000:
        a = rng.randint(1, size - 60)
        lines.append(f"{a} {a + rng.randint(1, 60)}\n")
    return f"{size} {len(lines)} 1 {size}\n" + "".join(lines)
