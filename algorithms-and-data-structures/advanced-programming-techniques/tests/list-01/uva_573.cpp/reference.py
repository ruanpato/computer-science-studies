"""The climb of day d is U - (d - 1) * U * F / 100 and never negative; the height is a sum of fractions."""

from fractions import Fraction
from itertools import count


def solve(text: str) -> str:
    lines = []
    for line in text.splitlines():
        well, up, down, fatigue = map(int, line.split())
        if well == 0:
            break
        climbs = []
        for day in count(1):
            climbs.append(
                max(Fraction(0), up - (day - 1) * Fraction(up * fatigue, 100))
            )
            top = sum(climbs) - (day - 1) * down
            if top > well:
                lines.append(f"success on day {day}\n")
                break
            if top - down < 0:
                lines.append(f"failure on day {day}\n")
                break
    return "".join(lines)


def generate(rng) -> str:
    lines = []
    for _ in range(30):
        limit = rng.choice([5, 20, 100])
        numbers = [rng.randint(1, limit) for _ in range(3)] + [rng.randint(1, 100)]
        lines.append(" ".join(map(str, numbers)))
    return "\n".join(lines) + "\n0 0 0 0\n"
