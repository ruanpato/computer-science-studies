"""Prices every set of connections that gives power to all the schools, and takes the two cheapest."""

from itertools import combinations


def powers(schools: int, links: tuple) -> bool:
    group = {1}
    for _ in range(schools):
        for a, b, _cost in links:
            if a in group or b in group:
                group |= {a, b}
    return len(group) == schools


def plans(schools: int, links: list) -> list:
    return sorted(
        sum(cost for _, _, cost in chosen)
        for size in range(schools - 1, len(links) + 1)
        for chosen in combinations(links, size)
        if powers(schools, chosen)
    )


def solve(text: str) -> str:
    out = ""
    numbers = iter(map(int, text.split()))
    for _ in range(next(numbers)):
        schools, size = next(numbers), next(numbers)
        links = [(next(numbers), next(numbers), next(numbers)) for _ in range(size)]
        first, second = plans(schools, links)[:2]
        out += f"{first} {second}\n"
    return out


def generate(rng) -> str:
    cases = []
    for _ in range(3):
        schools = rng.randint(4, 6)
        pairs = list(combinations(range(1, schools + 1), 2))
        limit = rng.choice([3, 299])
        while True:
            chosen = rng.sample(pairs, rng.randint(schools, min(len(pairs), 9)))
            links = [(*rng.sample(pair, 2), rng.randint(2, limit)) for pair in chosen]
            if powers(schools, links):
                break
        lines = [f"{a} {b} {cost}\n" for a, b, cost in links]
        cases.append(f"{schools} {len(links)}\n" + "".join(lines))
    return f"{len(cases)}\n" + "".join(cases)


def largest(rng) -> str:
    """Fewer than 15 cases with fewer than 100 schools, each pair of them joined."""
    cases = []
    for _ in range(14):
        lines = [
            f"{a} {b} {rng.randint(2, 299)}\n"
            for a, b in combinations(range(1, 100), 2)
        ]
        cases.append(f"99 {len(lines)}\n" + "".join(lines))
    return "14\n" + "".join(cases)


RUNS = 30
