"""Takes each station out and counts the groups that are left."""


def groups(stations: set, lines: list) -> int:
    found = 0
    left = set(stations)
    while left:
        found += 1
        group = {left.pop()}
        grew = True
        while grew:
            grew = False
            for a, b in lines:
                if a in stations and b in stations and (a in group) != (b in group):
                    group |= {a, b}
                    grew = True
        left -= group
    return found


def solve(text: str) -> str:
    out = ""
    numbers = iter(map(int, text.split()))
    while True:
        size, targets = next(numbers), next(numbers)
        if size == 0:
            return out
        lines = []
        while (line := (next(numbers), next(numbers))) != (-1, -1):
            lines.append(line)
        values = [(-groups(set(range(size)) - {s}, lines), s) for s in range(size)]
        out += "".join(f"{s} {-value}\n" for value, s in sorted(values)[:targets])
        out += "\n"


def generate(rng) -> str:
    text = ""
    for _ in range(5):
        size = rng.randint(3, 10)
        names = rng.sample(range(size), size)
        lines = {frozenset((i, rng.randrange(i))) for i in range(1, size)}
        for _ in range(rng.choice([0, 0, 1, 3, 8])):
            lines.add(frozenset(rng.sample(range(size), 2)))
        text += f"{size} {rng.randint(1, size)}\n"
        for line in sorted(map(sorted, lines)):
            a, b = rng.sample(line, 2)
            text += f"{names[a]} {names[b]}\n"
        text += "-1 -1\n"
    return text + "0 0\n"


def largest(rng) -> str:
    """One long line of stations, the deepest search, with a few lines between near ones."""
    lines = [(i, i + 1) for i in range(9999)]
    lines += [(i, i + rng.randint(2, 50)) for i in range(0, 9900, 3)]
    body = "".join(f"{a} {b}\n" for a, b in lines)
    return f"10000 10000\n{body}-1 -1\n" * 10 + "0 0\n"
