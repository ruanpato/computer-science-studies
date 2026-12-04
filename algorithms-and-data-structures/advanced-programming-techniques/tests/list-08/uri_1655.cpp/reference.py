"""Multiplies the chances along every path without repeated intersections, with fractions."""

from fractions import Fraction
from itertools import permutations


def answers(text: str) -> list[Fraction]:
    out = []
    numbers = iter(map(int, text.split()))
    while size := next(numbers):
        chance = {}
        for _ in range(next(numbers)):
            a, b, percent = (next(numbers) for _ in range(3))
            chance[a, b] = chance[b, a] = Fraction(percent, 100)
        best = Fraction(0)
        for length in range(size - 1):
            for middle in permutations(range(2, size), length):
                product, here = Fraction(100), 1
                for there in (*middle, size):
                    product *= chance.get((here, there), 0)
                    here = there
                best = max(best, product)
        out.append(best)
    return out


def check(text: str, out: str) -> str | None:
    """The judge accepts a difference of a millionth, which is also the last digit printed."""
    expected, lines = answers(text), out.splitlines()
    if len(expected) != len(lines):
        return f"{len(lines)} lines for {len(expected)} instances"
    for answer, line in zip(expected, lines, strict=True):
        number, word = line.split()
        digits = number.partition(".")[2]
        if word != "percent" or len(digits) != 6:
            return f"the format of {line!r}"
        if abs(Fraction(number) - answer) > Fraction(1, 1_000_000):
            return f"{line!r} and not {float(answer):.9f}"
    return None


def generate(rng) -> str:
    out = ""
    for _ in range(3):
        size = rng.randint(2, 6)
        order = rng.sample(range(1, size + 1), size)
        streets = {frozenset((order[i], rng.choice(order[:i]))) for i in range(1, size)}
        for _ in range(rng.randint(0, size)):
            streets.add(frozenset(rng.sample(order, 2)))
        out += f"{size} {len(streets)}\n"
        for a, b in sorted(map(sorted, streets)):
            out += f"{a} {b} {rng.randint(1, 100)}\n"
    return out + "0\n"
