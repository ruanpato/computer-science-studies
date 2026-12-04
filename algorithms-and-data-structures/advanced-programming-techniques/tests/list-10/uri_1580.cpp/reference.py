"""Collects the different orders of a short word, and divides exact factorials for a long one."""

from itertools import permutations
from math import factorial


def solve(text: str) -> str:
    out = ""
    for word in text.split():
        if len(word) <= 7:
            count = len(set(permutations(word)))
        else:
            count = factorial(len(word))
            for letter in set(word):
                count //= factorial(word.count(letter))
        out += f"{count % (10**9 + 7)}\n"
    return out


def generate(rng) -> str:
    out = ""
    for length in (rng.randint(1, 7), rng.randint(1, 7), rng.randint(8, 1000)):
        letters = rng.sample("ABCDEFGHIJKLMNOPQRSTUVWXYZ", rng.randint(1, 26))
        out += "".join(rng.choice(letters) for _ in range(length)) + "\n"
    return out
