"""Relaxes every agreement until nothing changes, with and without the instant letters."""


def spread(cities: int, links: list, start: int) -> dict:
    time = {start: 0}
    for _ in range(cities):
        for x, y, hours in links:
            if x in time and time[x] + hours < time.get(y, 10**9):
                time[y] = time[x] + hours
    return time


def solve(text: str) -> str:
    out = ""
    numbers = iter(map(int, text.split()))
    while True:
        cities, agreements = next(numbers), next(numbers)
        if not cities:
            return out
        links = [tuple(next(numbers) for _ in range(3)) for _ in range(agreements)]
        reach = {c: spread(cities, links, c) for c in range(1, cities + 1)}
        links += [(x, y, 0) for x in reach for y in reach[x] if x in reach[y]]
        for _ in range(next(numbers)):
            start, end = next(numbers), next(numbers)
            time = spread(cities, links, start)
            out += f"{time.get(end, 'Nao e possivel entregar a carta')}\n"
        out += "\n"


def case(rng, cities: int, agreements: int, questions: int) -> str:
    out = f"{cities} {agreements}\n"
    for _ in range(agreements):
        x, y = rng.randint(1, cities), rng.randint(1, cities)
        out += f"{x} {y} {rng.randint(1, rng.choice([5, 1000]))}\n"
    out += f"{questions}\n"
    for _ in range(questions):
        out += f"{rng.randint(1, cities)} {rng.randint(1, cities)}\n"
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(3):
        cities = rng.randint(1, 8)
        out += case(rng, cities, rng.randint(0, min(cities**2, 14)), rng.randint(0, 6))
    return out + "0 0\n"


def largest(rng) -> str:
    """Every letter from a city to one with a larger number, so that no two are a country."""
    out = []
    for _ in range(5):
        links = [(x, y) for x in range(1, 501) for y in range(x + 1, 501)]
        out.append(f"500 {len(links)}\n")
        out += [f"{x} {y} {min(1000, (y - x) ** 2)}\n" for x, y in links]
        out.append("100\n" + "1 500\n" * 100)
    return "".join(out) + "0 0\n"
