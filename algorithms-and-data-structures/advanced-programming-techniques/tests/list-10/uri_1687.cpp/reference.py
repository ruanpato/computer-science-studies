"""Adds one point at a time to every pattern, after looking for a point in the middle of each segment."""


def neighbours(size: int) -> dict:
    points = [(row, column) for row in range(size) for column in range(size)]

    def between(a: tuple, b: tuple, p: tuple) -> bool:
        aligned = (b[0] - a[0]) * (p[1] - a[1]) == (b[1] - a[1]) * (p[0] - a[0])
        inside = min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
        return aligned and inside and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])

    return {
        a: [
            b
            for b in points
            if a != b and not any(between(a, b, p) for p in points if p not in (a, b))
        ]
        for a in points
    }


def solve(text: str) -> str:
    numbers = list(map(int, text.split()))
    out = ""
    for size, points in zip(numbers[::2], numbers[1::2], strict=True):
        if size == 0:
            break
        ways = neighbours(size)
        ending = dict.fromkeys(ways, 1)
        for _ in range(points - 1):
            ending = {a: sum(ending[b] for b in ways[a]) for a in ways}
        out += f"{sum(ending.values()) % 1300031}\n"
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(3):
        out += f"{rng.randint(2, 5)} {rng.randint(1, 30)}\n"
    return out + "0 0\n"


def largest(rng) -> str:
    return "15 99999\n" * 50 + "0 0\n"


RUNS = 40
