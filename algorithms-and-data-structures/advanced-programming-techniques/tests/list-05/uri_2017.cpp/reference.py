"""Fills the whole table of the edit distance."""


def distance(x: str, y: str) -> int:
    row = list(range(len(y) + 1))
    for i, a in enumerate(x, 1):
        above, row = row, [i]
        for j, b in enumerate(y, 1):
            row.append(min(above[j] + 1, row[-1] + 1, above[j - 1] + (a != b)))
    return row[-1]


def solve(text: str) -> str:
    x, limit, *others = text.split("\n")[:7]
    distances = [distance(x, y) for y in others]
    smallest = min(distances)
    if smallest > int(limit):
        return "-1\n"
    return f"{distances.index(smallest) + 1}\n{smallest}\n"


def edited(rng, x: str, letters: str, edits: int) -> str:
    for _ in range(edits):
        i = rng.randrange(len(x) + 1)
        cut = i + rng.choice([0, 1])
        x = x[:i] + rng.choice([rng.choice(letters), ""]) + x[cut:]
    return x


def generate(rng) -> str:
    letters = rng.choice(["ab", "abcdefghij"])
    x = "".join(rng.choice(letters) for _ in range(rng.randint(1, 15)))
    limit = rng.choice([1, 2, 5, 100])
    others = [edited(rng, x, letters, rng.randint(1, 20)) for _ in range(5)]
    return "\n".join([x, str(limit), *others]) + "\n"


def largest(rng) -> str:
    """Strings of one letter, where every diagonal runs to the end, and a change at each tenth."""
    x = "a" * 100_000
    y = list(x)
    for i in range(101):
        y[900 * i + 500] = "b"
    return "\n".join([x, "100", *["".join(y)] * 5]) + "\n"


RUNS = 150
