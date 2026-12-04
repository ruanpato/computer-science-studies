"""Gives each parent every combination of alleles of their group, and takes every allele from each one."""

from itertools import combinations_with_replacement


def solve(text: str) -> str:
    numbers = iter(map(int, text.split()))
    size, questions = next(numbers), next(numbers)

    def read_group() -> frozenset:
        return frozenset(next(numbers) for _ in range(next(numbers)))

    children = {frozenset()}
    for _ in range(size):
        group = read_group()
        alleles = set()
        for combination in combinations_with_replacement(range(size + 1), size):
            if set(combination) - {0} == group:  # 0 is the allele with no antigen
                alleles.update(combination)
        children = {child | {allele} for child in children for allele in alleles}
    possible = {child - {0} for child in children}
    return "".join(
        "Y\n" if read_group() in possible else "N\n" for _ in range(questions)
    )


def generate(rng) -> str:
    size, questions = rng.randint(1, 5), 12
    out = f"{size} {questions}\n"
    for _ in range(size + questions):
        group = rng.sample(range(1, size + 1), rng.randint(0, size))
        out += " ".join(map(str, [len(group), *group])) + "\n"
    return out
