"""Tries every choice of one of the two sizes for each volunteer."""

from itertools import product

SIZES = ["XXL", "XL", "L", "M", "S", "XS"]


def solve(text: str) -> str:
    words = iter(text.split())
    out = ""
    for _ in range(int(next(words))):
        shirts, volunteers = int(next(words)), int(next(words))
        fits = [(next(words), next(words)) for _ in range(volunteers)]
        possible = any(
            all(choice.count(size) <= shirts // 6 for size in SIZES)
            for choice in product(*fits)
        )
        out += "YES\n" if possible else "NO\n"
    return out


def generate(rng) -> str:
    cases = []
    for _ in range(4):
        shirts = rng.choice([6, 12])
        sizes = rng.sample(SIZES, rng.randint(2, 6))
        fits = [rng.sample(sizes, 2) for _ in range(rng.randint(1, min(shirts, 8)))]
        cases.append(f"{shirts} {len(fits)}\n" + "".join(f"{a} {b}\n" for a, b in fits))
    return f"{len(cases)}\n" + "".join(cases)
