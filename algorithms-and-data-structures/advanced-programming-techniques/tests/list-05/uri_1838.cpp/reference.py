"""Tries every set of requests that do not overlap."""

from itertools import combinations, pairwise


def solve(text: str) -> str:
    _, *numbers = map(int, text.split())
    requests = sorted(zip(numbers[::2], numbers[1::2], strict=True))
    best = 0
    for size in range(1, len(requests) + 1):
        for chosen in combinations(requests, size):
            if all(a[1] <= b[0] for a, b in pairwise(chosen)):
                best = max(best, sum(to - start for start, to in chosen))
    return f"{best}\n"


def generate(rng) -> str:
    size, last = rng.randint(1, 10), rng.choice([8, 30, 3600])
    out = f"{size}\n"
    for _ in range(size):
        start, to = sorted(rng.sample(range(1, last + 1), 2))
        out += f"{start} {to}\n"
    return out
