"""Tries every way to spread the friends over the simple paths from the first city to the last."""

from collections import Counter
from itertools import combinations_with_replacement, pairwise


def cheapest(cities: int, price: dict, friends: int, seats: int) -> int | None:
    paths = []

    def go(path: list) -> None:
        if path[-1] == cities:
            paths.append([frozenset(leg) for leg in pairwise(path)])
            return
        for city in range(2, cities + 1):
            if city not in path and frozenset((path[-1], city)) in price:
                go([*path, city])

    go([1])
    costs = []
    for chosen in combinations_with_replacement(paths, friends):
        used = Counter(leg for path in chosen for leg in path)
        if all(people <= seats for people in used.values()):
            costs.append(sum(price[leg] * people for leg, people in used.items()))
    return min(costs, default=None)


def solve(text: str) -> str:
    numbers = iter(map(int, text.split()))
    out = ""
    for instance, cities in enumerate(numbers, 1):
        price = {}
        for _ in range(next(numbers)):
            a, b, cost = (next(numbers) for _ in range(3))
            price[frozenset((a, b))] = cost
        answer = cheapest(cities, price, next(numbers), next(numbers))
        out += f"Instancia {instance}\n{'impossivel' if answer is None else answer}\n\n"
    return out


def generate(rng) -> str:
    out = ""
    for _ in range(3):
        cities = rng.randint(2, 5)
        pairs = [(a, b) for a in range(1, cities + 1) for b in range(a + 1, cities + 1)]
        routes = rng.sample(pairs, rng.randint(max(1, len(pairs) - 3), len(pairs)))
        out += f"{cities} {len(routes)}\n"
        for pair in routes:
            a, b = rng.sample(pair, 2)
            out += f"{a} {b} {rng.randint(1, 9)}\n"
        out += f"{rng.randint(1, 4)} {rng.randint(1, 3)}\n"
    return out


def largest(rng) -> str:
    pairs = [(a, b) for a in range(1, 101) for b in range(a + 1, 101)]
    out = ""
    for _ in range(20):
        out += "100 4950\n"
        out += "".join(f"{a} {b} {rng.randint(1, 1000)}\n" for a, b in pairs)
        out += "99000 1000\n"
    return out
