"""Tries every set of years for the replacements."""

from itertools import product


def solve(text: str) -> str:
    out = ""
    numbers = iter(map(int, text.split()))
    for years in numbers:
        first_age, max_age, price = (next(numbers) for _ in range(3))
        upkeep = [next(numbers) for _ in range(max_age)]
        value = [0] + [next(numbers) for _ in range(max_age)]
        plans = []
        for choice in product([True, False], repeat=years):
            age, cost = first_age, 0
            for replaced in choice:
                if replaced:
                    cost += price - value[age]
                    age = 0
                elif age == max_age:
                    break
                cost += upkeep[age]
                age += 1
            else:
                # A replacement in the earliest year where two plans differ comes first
                plans.append((cost, [not replaced for replaced in choice]))
        cost, kept = min(plans)
        chosen = [str(year) for year, keep in enumerate(kept, 1) if not keep]
        out += f"{cost}\n{' '.join(chosen) or 0}\n"
    return out


def case(rng, years: int, max_age: int, price: int, upkeep: int) -> str:
    costs = " ".join(str(rng.randint(1, upkeep)) for _ in range(max_age))
    values = " ".join(str(rng.randint(1, price)) for _ in range(max_age))
    return f"{years} {rng.randint(1, max_age)} {max_age} {price}\n{costs}\n{values}\n"


def generate(rng) -> str:
    return "".join(
        case(rng, rng.randint(1, 9), rng.randint(1, 6), rng.choice([3, 20]), 10)
        for _ in range(3)
    )


def largest(rng) -> str:
    return case(rng, 2000, 2000, 1000, 1000)
