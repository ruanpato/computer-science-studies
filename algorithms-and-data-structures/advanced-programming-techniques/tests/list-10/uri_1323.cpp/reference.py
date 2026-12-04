"""Counts the squares by their corner and their side."""


def solve(text: str) -> str:
    out = ""
    for size in map(int, text.split()):
        if size == 0:
            break
        count = sum(
            size - max(row, column) for row in range(size) for column in range(size)
        )
        out += f"{count}\n"
    return out


def generate(rng) -> str:
    return "".join(f"{rng.randint(1, 100)}\n" for _ in range(5)) + "0\n"
