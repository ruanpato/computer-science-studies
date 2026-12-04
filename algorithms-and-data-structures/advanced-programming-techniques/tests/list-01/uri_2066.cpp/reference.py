"""Counts the numbers one by one up to five digits, and by pairs of digits from the ends above that."""

from functools import cache


@cache
def smaller(digits: int, first: bool) -> tuple[int, int]:
    """How many strings of digits are smaller than their reverse, and how many equal it.

    The first digit of a number is not 0.
    """
    start = 1 if first else 0
    if digits == 0:
        return 0, 1
    if digits == 1:
        return 0, 10 - start
    inner_smaller, inner_equal = smaller(digits - 2, False)
    inner = 10 ** (digits - 2)
    less = same = 0
    for left in range(start, 10):
        for right in range(10):
            less += inner if left < right else inner_smaller * (left == right)
            same += inner_equal * (left == right)
    return less, same


def solve(text: str) -> str:
    digits = int(text)
    if digits > 5:
        return f"{smaller(digits, True)[0]}\n"
    numbers = range(10 ** (digits - 1), 10**digits)
    return f"{sum(n < int(str(n)[::-1]) for n in numbers)}\n"


def generate(rng) -> str:
    return f"{rng.randint(1, 18)}\n"


RUNS = 20
