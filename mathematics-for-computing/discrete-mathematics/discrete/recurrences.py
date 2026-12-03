"""Recurrences, and the closed forms of those that have one.

Each Recurrence counts something in two ways: `terms` follows the recurrence, and `closed` goes straight to the answer. All
the closed forms are computed with whole numbers, also the ones with a square root of 5 or with e in them.
"""

import math
from collections.abc import Callable, Sequence
from typing import NamedTuple

from discrete.counting import binomial, factorial

# ---------------------------------------------------------------- the Stirling numbers


def stirling_second(rows: int) -> list[list[int]]:
    """S(n, k) for n and k from 0: the ways to split n things into k groups, none of them empty.

    The last thing is alone in its group, or joins one of the k groups of the others: S(n - 1, k - 1) + k S(n - 1, k).
    """
    return triangle(rows, lambda n, k: k)


def stirling_first(rows: int) -> list[list[int]]:
    """c(n, k) for n and k from 0: the ways to seat n people at k round tables, none of them empty.

    The last one opens a table, or sits to the right of one of the n - 1 others: c(n - 1, k - 1) + (n - 1) c(n - 1, k).
    """
    return triangle(rows, lambda n, k: n - 1)


def triangle(rows: int, factor: Callable[[int, int], int]) -> list[list[int]]:
    table = [[1]]
    for n in range(1, rows):
        above = [*table[-1], 0]
        table.append(
            [0, *(above[k - 1] + factor(n, k) * above[k] for k in range(1, n + 1))]
        )
    return table[:rows]


def stirling_second_closed(n: int, k: int) -> int:
    """The sum of (-1)^(k - j) C(k, j) j^n over j, divided by k!.

    The sum counts the ways to send n things to k named groups and leave none empty, by inclusion and exclusion. The
    names make each split be counted k! times.
    """
    total = sum((-1) ** (k - j) * binomial(k, j) * j**n for j in range(k + 1))
    return total // factorial(k)


def stirling_first_column(n: int, k: int) -> int:
    """c(n, k) for k from 1 to 3 and n >= 1, with sums of 1 / i. The other columns have no closed form here.

    c(n, 1) = (n - 1)!, c(n, 2) = (n - 1)! H and c(n, 3) = (n - 1)! (H^2 - H2) / 2, where H adds 1 / i and H2 adds 1 / i^2
    for i below n. The fractions are kept whole by the factorial.
    """
    whole = factorial(n - 1)
    h = sum(whole // i for i in range(1, n))
    if k == 1:
        return whole
    if k == 2:
        return h
    squares = sum((whole // i) ** 2 for i in range(1, n))
    return (h * h - squares) // (2 * whole)


# ---------------------------------------------------------------- recurrences of one index


class Recurrence(NamedTuple):
    name: str
    counts: str
    rule: str
    formula: str
    terms: Callable[[int], list[int]]  # the first terms, from n = 0
    closed: Callable[[int], int]


def follow(
    first: Sequence[int], step: Callable[[int, list[int]], int]
) -> Callable[[int], list[int]]:
    """The terms that start with these and go on with step(n, the terms before)."""

    def terms(count: int) -> list[int]:
        found = list(first)
        while len(found) < count:
            found.append(step(len(found), found))
        return found[:count]

    return terms


def golden_power(n: int) -> tuple[int, int]:
    """a and b with ((1 + sqrt 5) / 2)^n = (a + b sqrt 5) / 2. They are the Lucas and the Fibonacci numbers.

    The products stay in whole numbers: (a + b r)(c + d r) / 4 = ((ac + 5bd) / 2 + (ad + bc) / 2 r) / 2, with r = sqrt 5.
    """
    result, base = (2, 0), (1, 1)
    while n:
        if n % 2:
            result = golden_product(result, base)
        base = golden_product(base, base)
        n //= 2
    return result


def golden_product(x: tuple[int, int], y: tuple[int, int]) -> tuple[int, int]:
    (a, b), (c, d) = x, y
    return (a * c + 5 * b * d) // 2, (a * d + b * c) // 2


def derangements_closed(n: int) -> int:
    """n! times the first n + 1 terms of the series of 1 / e. From n = 1 on, it is the whole number nearest to n! / e."""
    return sum((-1) ** i * factorial(n) // factorial(i) for i in range(n + 1))


def merge_closed(n: int) -> int:
    """n L - 2^L + 1, where L is the logarithm of n in base 2, rounded up."""
    levels = (n - 1).bit_length() if n else 0
    return n * levels - 2**levels + 1


RECURRENCES = {
    "hanoi": Recurrence(
        "towers of Hanoi",
        "moves for n discs",
        "T(n) = 2 T(n - 1) + 1, T(0) = 0",
        "2^n - 1",
        follow([0], lambda n, t: 2 * t[n - 1] + 1),
        lambda n: 2**n - 1,
    ),
    "pizza": Recurrence(
        "pizza cuts",
        "most pieces after n straight cuts",
        "P(n) = P(n - 1) + n, P(0) = 1",
        "n (n + 1) / 2 + 1",
        follow([1], lambda n, t: t[n - 1] + n),
        lambda n: n * (n + 1) // 2 + 1,
    ),
    "fibonacci": Recurrence(
        "Fibonacci",
        "ways to climb n - 1 steps by one or by two",
        "F(n) = F(n - 1) + F(n - 2), F(0) = 0, F(1) = 1",
        "(g^n - (1 - g)^n) / sqrt 5, g = (1 + sqrt 5) / 2",
        follow([0, 1], lambda n, t: t[n - 1] + t[n - 2]),
        lambda n: golden_power(n)[1],
    ),
    "derangements": Recurrence(
        "derangements",
        "ways to give n hats back, all to the wrong heads",
        "D(n) = (n - 1) (D(n - 1) + D(n - 2)), D(0) = 1, D(1) = 0",
        "n! (1/0! - 1/1! + 1/2! - ... +- 1/n!)",
        follow([1, 0], lambda n, t: (n - 1) * (t[n - 1] + t[n - 2])),
        derangements_closed,
    ),
    "catalan": Recurrence(
        "Catalan",
        "ways to match n pairs of brackets",
        "C(n) = C(0) C(n - 1) + ... + C(n - 1) C(0), C(0) = 1",
        "C(2n, n) / (n + 1)",
        follow([1], lambda n, t: sum(t[i] * t[n - 1 - i] for i in range(n))),
        lambda n: binomial(2 * n, n) // (n + 1),
    ),
    "merge": Recurrence(
        "merge sort",
        "most comparisons for n items",
        "M(n) = M(n / 2 down) + M(n / 2 up) + n - 1, M(0) = M(1) = 0",
        "n L - 2^L + 1, L = log2 n up",
        follow([0, 0], lambda n, t: t[n // 2] + t[(n + 1) // 2] + n - 1),
        merge_closed,
    ),
}


def linear_term(coefficients: Sequence[int], first: Sequence[int], n: int) -> int:
    """The term n of t(n) = c1 t(n - 1) + ... + ck t(n - k), in about log2(n) steps and without the terms before.

    x^n and its remainder by x^k - c1 x^(k - 1) - ... - ck give the same term, because the recurrence says that the
    divisor counts as zero. The remainder has k coefficients, and they say how to add up the first k terms. The powers of
    x come from square-and-multiply, the same as in modular.power.
    """
    size = len(coefficients)

    def product(a: list[int], b: list[int]) -> list[int]:
        full = [0] * (2 * size - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                full[i + j] += x * y
        for top in range(2 * size - 2, size - 1, -1):
            for back, factor in enumerate(coefficients, start=1):
                full[top - back] += full[top] * factor
        return full[:size]

    result = [1] + [0] * (size - 1)
    base = [0, 1] + [0] * (size - 2) if size > 1 else [coefficients[0]]
    while n:
        if n % 2:
            result = product(result, base)
        base = product(base, base)
        n //= 2
    return sum(x * y for x, y in zip(result, first, strict=True))


def derangements_rounded(n: int) -> int:
    """n! / e to the nearest whole number, in floating point. It is right up to n = 18."""
    return round(math.factorial(n) / math.e)
