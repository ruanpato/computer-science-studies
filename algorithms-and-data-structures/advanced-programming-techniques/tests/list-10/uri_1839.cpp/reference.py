"""Lists every place for the walls of a region and counts those that differ from today."""

from itertools import combinations


def solve(text: str) -> str:
    words = text.split()
    rows = int(words[0])
    plan = words[2 : 2 + rows]
    numbers = list(map(int, words[2 + rows :]))
    out = ""
    for i in range(0, len(numbers), 4):
        top, left, bottom, right = numbers[i : i + 4]
        region = "".join(row[left - 1 : right] for row in plan[top - 1 : bottom])
        today = tuple(i for i, square in enumerate(region) if square == "#")
        others = 0
        for places in combinations(range(len(region)), len(today)):
            others += places != today
        out += f"{others % (10**9 + 7)}\n"
    return out


def generate(rng) -> str:
    rows, columns = rng.randint(2, 5), rng.randint(2, 3)
    if rng.random() < 0.5:
        rows, columns = columns, rows
    density = rng.random()
    out = f"{rows} {columns}\n"
    for _ in range(rows):
        out += (
            "".join("#" if rng.random() < density else "." for _ in range(columns))
            + "\n"
        )
    for _ in range(5):
        top, bottom = sorted(rng.sample(range(1, rows + 1), 2))
        left, right = sorted(rng.sample(range(1, columns + 1), 2))
        out += f"{top} {left} {bottom} {right}\n"
    return out
