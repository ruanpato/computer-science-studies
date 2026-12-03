"""Generating functions: the terms of a recurrence as the coefficients of one power series.

A series is the list of its first coefficients, a[0] + a[1] x + a[2] x^2 + ..., and every operation keeps that many. No x is
ever given a value, so nothing has to converge.
"""

from collections.abc import Sequence


def product(a: Sequence[int], b: Sequence[int], terms: int) -> list[int]:
    """The coefficient n is the sum of a[i] b[n - i]."""
    return [
        sum(a[i] * b[n - i] for i in range(n + 1) if i < len(a) and n - i < len(b))
        for n in range(terms)
    ]


def quotient(above: Sequence[int], below: Sequence[int], terms: int) -> list[int]:
    """The series q with q times below = above, when below starts with 1.

    The product gives q[n] + below[1] q[n - 1] + below[2] q[n - 2] + ... = above[n], and this is a recurrence for q[n]. The
    divisor of a quotient of polynomials is the rule of a linear recurrence, and the other way round.
    """
    if not below or below[0] != 1:
        raise ValueError("the divisor has to start with 1")
    found: list[int] = []
    for n in range(terms):
        back = sum(
            below[i] * found[n - i] for i in range(1, min(n, len(below) - 1) + 1)
        )
        found.append((above[n] if n < len(above) else 0) - back)
    return found


def fibonacci(terms: int) -> list[int]:
    """x / (1 - x - x^2)."""
    return quotient([0, 1], [1, -1, -1], terms)


def hanoi(terms: int) -> list[int]:
    """x / ((1 - x) (1 - 2x)) = 1 / (1 - 2x) - 1 / (1 - x)."""
    return quotient([0, 1], product([1, -1], [1, -2], 3), terms)


def catalan(terms: int) -> list[int]:
    """The series with C = 1 + x C^2. Each pass makes one more coefficient right, because x shifts the square by one."""
    found = [0] * terms
    for _ in range(terms):
        found = [1, *product(found, found, terms - 1)] if terms else []
    return found


def stirling_second_column(k: int, terms: int) -> list[int]:
    """S(n, k) for n from 0: x^k / ((1 - x) (1 - 2x) ... (1 - kx))."""
    below = [1]
    for j in range(1, k + 1):
        below = product(below, [1, -j], len(below) + 1)
    return quotient([0] * k + [1], below, terms)


def stirling_first_row(n: int) -> list[int]:
    """c(n, k) for k from 0: the polynomial x (x + 1) ... (x + n - 1)."""
    row = [1]
    for j in range(n):
        row = product(row, [j, 1], len(row) + 1)
    return row
