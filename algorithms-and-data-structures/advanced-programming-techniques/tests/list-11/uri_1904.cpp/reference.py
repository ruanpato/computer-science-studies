"""Writes every number of the game, or counts them with an exact binomial when they are many."""

from itertools import combinations_with_replacement
from math import comb, prod


def solve(text: str) -> str:
    a, b = sorted(map(int, text.split()))
    if a == b:
        return "?\n"
    primes = [n for n in range(max(a, 2), b + 1) if all(n % d for d in range(2, n))]
    factors = b - a
    if not primes:
        count = 0
    elif (count := comb(factors + len(primes) - 1, factors)) <= 5000:
        count = len(set(map(prod, combinations_with_replacement(primes, factors))))
    return "Alice\n" if count % 2 == 1 else "Bob\n"


def generate(rng) -> str:
    top = rng.choice([4, 12, 60, 400])
    return f"{rng.randint(0, top)} {rng.randint(0, top)}\n"


def largest(_rng) -> str:
    return "0 10000000\n"


RUNS = 150
