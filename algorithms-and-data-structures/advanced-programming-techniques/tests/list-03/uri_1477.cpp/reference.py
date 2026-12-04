"""Changes the symbols one by one and counts them one by one."""


def solve(text: str) -> str:
    out = ""
    lines = iter(text.splitlines())
    for line in lines:
        size, operations = map(int, line.split())
        symbols = [0] * size
        for _ in range(operations):
            kind, a, b = next(lines).split()
            part = slice(int(a) - 1, int(b))
            if kind == "M":
                symbols[part] = [(symbol + 1) % 3 for symbol in symbols[part]]
            else:
                out += " ".join(str(symbols[part].count(s)) for s in range(3)) + "\n"
        out += "\n"
    return out


def operation(rng, size: int) -> str:
    a, b = sorted(rng.randint(1, size) for _ in range(2))
    return f"{rng.choice('MC')} {a} {b}\n"


def generate(rng) -> str:
    out = ""
    for _ in range(3):
        size, operations = rng.randint(1, 20), rng.randint(0, 20)
        out += f"{size} {operations}\n"
        out += "".join(operation(rng, size) for _ in range(operations))
    return out


def largest(rng) -> str:
    lines = [operation(rng, 100_000) for _ in range(1_000_000)]
    return "100000 1000000\n" + "".join(lines)
