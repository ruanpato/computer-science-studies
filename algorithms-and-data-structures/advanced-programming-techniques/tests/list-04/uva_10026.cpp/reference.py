"""Tries every order of the jobs; permutations() yields them in lexicographic order."""

from itertools import permutations


def total_fine(order: tuple, jobs: list) -> int:
    day = total = 0
    for number in order:
        days, fine = jobs[number - 1]
        total += day * fine
        day += days
    return total


def solve(text: str) -> str:
    numbers = iter(map(int, text.split()))
    answers = []
    for _ in range(next(numbers)):
        jobs = [(next(numbers), next(numbers)) for _ in range(next(numbers))]
        orders = permutations(range(1, len(jobs) + 1))
        best = min(orders, key=lambda order: total_fine(order, jobs))
        answers.append(" ".join(map(str, best)) + "\n")
    return "\n".join(answers)


def generate(rng) -> str:
    cases = []
    for _ in range(6):
        limit = rng.choice([3, 10, 1000])
        size = rng.randint(1, 6)
        jobs = [f"{rng.randint(1, limit)} {rng.randint(1, limit)}" for _ in range(size)]
        cases.append(f"{size}\n" + "\n".join(jobs) + "\n")
    return f"{len(cases)}\n\n" + "\n".join(cases)
