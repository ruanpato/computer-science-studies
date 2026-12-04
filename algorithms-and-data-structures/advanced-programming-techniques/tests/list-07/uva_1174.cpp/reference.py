"""Tries every set of links with one link fewer than the cities."""

from itertools import combinations


def connects(cities: int, links: tuple) -> bool:
    group = {links[0][0]} if links else set()
    for _ in links:
        for a, b, _cost in links:
            if a in group or b in group:
                group |= {a, b}
    return len(group) == cities or cities == 1


def solve(text: str) -> str:
    words = iter(text.split())
    answers = []
    for _ in range(int(next(words))):
        cities, size = int(next(words)), int(next(words))
        links = [(next(words), next(words), int(next(words))) for _ in range(size)]
        costs = [
            sum(cost for _, _, cost in chosen)
            for chosen in combinations(links, cities - 1)
            if connects(cities, chosen)
        ]
        answers.append(f"{min(costs)}\n")
    return "\n".join(answers)


CITIES = ["Tatooine", "Gotham", "Narnia", "Springfl", "Pasargad", "Hogsmead"]


def generate(rng) -> str:
    cases = []
    for _ in range(4):
        cities = rng.sample(CITIES, rng.randint(2, 6))
        links = [(city, rng.choice(cities[:i])) for i, city in enumerate(cities) if i]
        for _ in range(rng.randint(0, 5)):
            links.append(tuple(rng.sample(cities, 2)))
        rng.shuffle(links)
        limit = rng.choice([2, 30])
        lines = [f"{a} {b} {rng.randint(1, limit)}\n" for a, b in links]
        cases.append(f"{len(cities)}\n{len(links)}\n" + "".join(lines))
    return f"{len(cases)}\n\n" + "\n".join(cases)


def largest(rng) -> str:
    cases = []
    for _ in range(10):
        links = [(f"city{i}", f"city{rng.randrange(i)}") for i in range(1, 2000)]
        while len(links) < 50000:
            a, b = rng.sample(range(2000), 2)
            links.append((f"city{a}", f"city{b}"))
        lines = [f"{a} {b} {rng.randint(1, 30)}\n" for a, b in links]
        cases.append("2000\n50000\n" + "".join(lines))
    return "10\n\n" + "\n".join(cases)
