"""Finds the longest piece that each two circular codes share, and tries every way to split the people."""


def longest(one: str, other: str) -> int:
    def pieces(code: str, length: int) -> set:
        return {(code + code)[start : start + length] for start in range(len(code))}

    return max(n for n in range(len(one) + 1) if pieces(one, n) & pieces(other, n))


def solve(text: str) -> str:
    words = iter(text.split())
    out = ""
    for size in words:
        percent = int(next(words))
        codes = [next(words) for _ in range(int(size))]
        people = range(len(codes))
        pairs = [
            (a, b)
            for a in people
            for b in range(a)
            if 100 * longest(codes[a], codes[b]) >= percent * len(codes[a])
        ]
        splits = range(
            1, 2 ** (len(codes) - 1)
        )  # The last person is always on the other side
        out += f"{min(sum((s >> a ^ s >> b) & 1 for a, b in pairs) for s in splits)}\n"
    return out


def generate(rng) -> str:
    size, length = rng.randint(2, 8), rng.randint(1, 9)
    percent = rng.choice(
        [0, 100, rng.randint(1, 99), 100 * rng.randint(0, length) // length]
    )
    letters = rng.choice(["AT", "ATCG"])
    out = f"{size} {percent}\n"
    for _ in range(size):
        out += "".join(rng.choices(letters, k=length)) + "\n"
    return out


def largest(rng) -> str:
    out = "50 10\n"
    for _ in range(50):
        out += "".join(rng.choices("ATCG", k=10000)) + "\n"
    return out


RUNS = 100
