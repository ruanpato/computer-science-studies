"""Keeps the list of what was found and adds up the part inside each rectangle."""


def solve(text: str) -> str:
    out = ""
    lines = iter(text.splitlines())
    while True:
        width, height, price = map(int, next(lines).split())
        if not (width or height or price):
            return out
        found = []
        for _ in range(int(next(lines))):
            kind, *numbers = next(lines).split()
            if kind == "A":
                found.append(tuple(map(int, numbers)))
                continue
            x, y, z, w = map(int, numbers)
            columns = range(min(x, z), max(x, z) + 1)
            rows = range(min(y, w), max(y, w) + 1)
            total = sum(n for n, i, j in found if i in columns and j in rows)
            out += f"{total * price}\n"
        out += "\n"


def generate(rng) -> str:
    out = ""
    for _ in range(3):
        width, height, messages = (
            rng.randint(1, 8),
            rng.randint(1, 8),
            rng.randint(1, 15),
        )
        out += f"{width} {height} {rng.randint(1, 10)}\n{messages}\n"
        for _ in range(messages):
            x, z = rng.randrange(width), rng.randrange(width)
            y, w = rng.randrange(height), rng.randrange(height)
            out += rng.choice(
                [f"A {rng.randint(1, 10)} {x} {y}\n", f"P {x} {y} {z} {w}\n"]
            )
    return out + "0 0 0\n"
