"""Keeps the bytes in a list and adds the hash of each portion from its definition."""


def solve(text: str) -> str:
    words = iter(text.split())
    out = ""
    while True:
        base, prime, length, commands = (int(next(words)) for _ in range(4))
        if base == 0:
            return out
        memory = [0] * (length + 1)
        for _ in range(commands):
            kind, a, b = next(words), int(next(words)), int(next(words))
            if kind == "E":
                memory[a] = b
            else:
                total = sum(memory[i] * base ** (b - i) for i in range(a, b + 1))
                out += f"{total % prime}\n"
        out += "-\n"


def generate(rng) -> str:
    out = ""
    for _ in range(3):
        prime = rng.choice([3, 5, 7, 11, 101, 65537, 999999937])
        base = rng.randint(2, prime - 1)
        length, commands = rng.randint(1, 12), rng.randint(1, 20)
        out += f"{base} {prime} {length} {commands}\n"
        for _ in range(commands):
            if rng.random() < 0.5:
                value = rng.choice([0, base - 1, rng.randrange(base)])
                out += f"E {rng.randint(1, length)} {value}\n"
            else:
                first, last = sorted(rng.choices(range(1, length + 1), k=2))
                out += f"H {first} {last}\n"
    return out + "0 0 0 0\n"


def largest(rng) -> str:
    out = "999999935 999999937 100000 100000\n"
    for _ in range(50000):
        out += f"E {rng.randint(1, 100000)} {rng.randrange(999999935)}\n"
        first, last = sorted(rng.choices(range(1, 100001), k=2))
        out += f"H {first} {last}\n"
    return out + "0 0 0 0\n"
