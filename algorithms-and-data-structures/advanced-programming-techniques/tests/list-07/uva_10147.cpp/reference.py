"""Any cheapest set of highways is right: checks that the one printed joins the towns, and tries every other."""

from itertools import combinations
from math import dist, isclose


def joined(towns: int, highways: list) -> bool:
    group = {1}
    for _ in range(towns):
        for a, b in highways:
            if a in group or b in group:
                group |= {a, b}
    return len(group) == towns


def check_case(towns: list, existing: list, answer: str) -> str | None:
    size = len(towns)
    if joined(size, existing):
        right = answer == "No new highways need\n"
        return None if right else f"no highway is needed, and it prints:\n{answer}"
    built = [tuple(map(int, line.split(" "))) for line in answer.splitlines()]

    def total(highways) -> float:
        return sum(dist(towns[a - 1], towns[b - 1]) for a, b in highways)

    if not joined(size, existing + built):
        return f"the towns {towns} with {existing} are not joined by {built}"
    pairs = list(combinations(range(1, size + 1), 2))
    for new in range(1, size):
        for chosen in combinations(pairs, new):
            cost, printed = total(chosen), total(built)
            cheaper = cost < printed and not isclose(cost, printed)
            if cheaper and joined(size, existing + list(chosen)):
                return f"for {towns} with {existing}, {chosen} beats {built}"
    return None


def check(text: str, output: str) -> str | None:
    numbers = iter(map(int, text.split()))
    answers = output.split("\n\n")
    cases = next(numbers)
    if len(answers) != cases:
        return f"{len(answers)} answers for {cases} cases:\n{output}"
    for i, answer in enumerate(answers):
        towns = [(next(numbers), next(numbers)) for _ in range(next(numbers))]
        existing = [(next(numbers), next(numbers)) for _ in range(next(numbers))]
        wrong = check_case(towns, existing, answer + "\n" * (i < cases - 1))
        if wrong:
            return wrong
    return None


def generate(rng) -> str:
    cases = []
    for _ in range(4):
        size, limit = rng.randint(1, 6), rng.choice([2, 10000])
        towns: set = set()
        while len(towns) < size:
            towns.add((rng.randint(-limit, limit), rng.randint(-limit, limit)))
        pairs = list(combinations(range(1, size + 1), 2))
        existing = rng.sample(pairs, rng.randint(0, min(len(pairs), 5)))
        lines = [f"{x} {y}\n" for x, y in rng.sample(sorted(towns), size)]
        lines += [f"{len(existing)}\n"] + [f"{a} {b}\n" for a, b in existing]
        cases.append(f"{size}\n" + "".join(lines))
    return f"{len(cases)}\n\n" + "\n".join(cases)


def largest(rng) -> str:
    cases = []
    for _ in range(10):
        lines = [f"{rng.randint(-10000, 10000)} {i}\n" for i in range(750)]
        highways = [f"{a} {a + 1}\n" for a in range(1, 750, 3)]
        cases.append(
            "750\n" + "".join(lines) + f"{len(highways)}\n" + "".join(highways)
        )
    return "10\n\n" + "\n".join(cases)


RUNS = 40
