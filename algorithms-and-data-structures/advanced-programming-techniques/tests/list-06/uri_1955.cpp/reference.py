"""Puts the orcas in the two tanks in every possible way."""

from itertools import combinations, product


def solve(text: str) -> str:
    size, *numbers = map(int, text.split())
    fights = [
        (a, b) for a, b in combinations(range(size), 2) if not numbers[a * size + b]
    ]
    for tanks in product([0, 1], repeat=size):
        if all(tanks[a] != tanks[b] for a, b in fights):
            return "Bazinga!\n"
    return "Fail!\n"


def generate(rng) -> str:
    size, chance = rng.randint(1, 9), rng.choice([0.4, 0.7, 0.85])
    share = [[1] * size for _ in range(size)]
    tanks = [rng.randint(0, 1) for _ in range(size)]
    planned = rng.random() < 0.5
    for a, b in combinations(range(size), 2):
        together = planned and tanks[a] == tanks[b]
        share[a][b] = share[b][a] = int(together or rng.random() < chance)
    return f"{size}\n" + "".join(" ".join(map(str, row)) + "\n" for row in share)
