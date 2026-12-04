"""Walks from the division point to each country and looks at which of the four has the residence."""

COUNTRIES = {"NE": (1, 1), "NO": (-1, 1), "SE": (1, -1), "SO": (-1, -1)}


def solve(text: str) -> str:
    lines = []
    numbers = iter(map(int, text.split()))
    while residences := next(numbers):
        centre = next(numbers), next(numbers)
        for _ in range(residences):
            right, up = next(numbers) - centre[0], next(numbers) - centre[1]
            inside = [
                name
                for name, (east, north) in COUNTRIES.items()
                if right * east > 0 and up * north > 0
            ]
            lines.append((inside or ["divisa"])[0] + "\n")
    return "".join(lines)


def generate(rng) -> str:
    cases = []
    for _ in range(4):
        limit = rng.choice([2, 9999])
        points = [
            f"{rng.randint(-limit, limit)} {rng.randint(-limit, limit)}"
            for _ in range(rng.randint(2, 10))
        ]
        cases.append(f"{len(points) - 1}\n" + "\n".join(points) + "\n")
    return "".join(cases) + "0\n"


RUNS = 20
