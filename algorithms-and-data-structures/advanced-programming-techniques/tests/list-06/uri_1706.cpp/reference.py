"""Uses each bridge or not, in every combination."""

from itertools import product


def solve(text: str) -> str:
    out = ""
    words = iter(text.split())
    for word in words:
        towers, bridges = int(word), int(next(words))
        start = [next(words) == "B" for _ in range(towers)]
        pairs = [(int(next(words)), int(next(words))) for _ in range(bridges)]
        answer = "N"
        for used in product([False, True], repeat=bridges):
            towers_on_b = list(start)
            for touched, (a, b) in zip(used, pairs, strict=True):
                towers_on_b[a - 1] ^= touched
                towers_on_b[b - 1] ^= touched
            if not any(towers_on_b):
                answer = "Y"
                break
        out += answer + "\n"
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(4):
        towers, bridges = rng.randint(2, 7), rng.randint(1, 7)
        out += f"{towers} {bridges}\n"
        out += " ".join(rng.choice("AAB") for _ in range(towers)) + "\n"
        for _ in range(bridges):
            a, b = rng.sample(range(1, towers + 1), 2)
            out += f"{a} {b}\n"
    return out
