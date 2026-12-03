"""Euclid's algorithm, what it gives besides the greatest common divisor, and powers and inverses modulo n."""

from collections.abc import Sequence
from typing import NamedTuple


class Division(NamedTuple):
    """One step: a = quotient times b + rest, with 0 <= rest < b."""

    a: int
    b: int
    quotient: int
    rest: int


def divisions(a: int, b: int) -> list[Division]:
    """The divisions of Euclid's algorithm. The last b is the greatest common divisor."""
    if a < 0 or b < 0:
        raise ValueError("the greatest common divisor here is for numbers from 0 up")
    steps = []
    while b:
        steps.append(Division(a, b, a // b, a % b))
        a, b = b, a % b
    return steps


def gcd(a: int, b: int) -> int:
    """What divides a and b also divides b and a mod b, and the other way round, so the gcd stays the same."""
    steps = divisions(a, b)
    return steps[-1].b if steps else a


class Row(NamedTuple):
    """A number of Euclid's algorithm as a combination of the two it started with: value = x a + y b."""

    value: int
    x: int
    y: int
    quotient: int | None = None  # of the row before by this one


def extended_rows(a: int, b: int) -> list[Row]:
    """Every row is the one two above minus the quotient times the one above, in the three columns.

    The first two rows are a = 1 a + 0 b and b = 0 a + 1 b, and the equation holds for a difference of two rows that have
    it. The last row has value 0, and the one before it the gcd.
    """
    if a < 0 or b < 0:
        raise ValueError("the greatest common divisor here is for numbers from 0 up")
    rows = [Row(a, 1, 0), Row(b, 0, 1)]
    while rows[-1].value:
        before, last = rows[-2:]
        q = before.value // last.value
        rows[-1] = last._replace(quotient=q)
        rows.append(
            Row(
                before.value - q * last.value,
                before.x - q * last.x,
                before.y - q * last.y,
            )
        )
    return rows


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    """g, x and y with g = gcd(a, b) = x a + y b."""
    row = extended_rows(a, b)[-2]
    return row.value, row.x, row.y


def inverse(a: int, n: int) -> int:
    """The number from 0 to n - 1 whose product with a is 1 modulo n. It exists when a and n have no common factor.

    From 1 = x a + y n, x a is 1 modulo n. When a common factor g is above 1, it divides every x a + y n, and 1 is none of
    them.
    """
    if n < 1:
        raise ValueError(f"a modulus goes from 1 up, not {n}")
    g, x, _ = extended_gcd(a % n, n)
    if g != 1:
        raise ValueError(f"{a} has no inverse modulo {n}: {g} divides both")
    return x % n


class Square(NamedTuple):
    """One bit of the exponent, from the highest: the square of the result, and times the base when the bit is 1."""

    bit: int
    exponent: int  # the bits that were read so far
    result: int


def power_steps(base: int, exponent: int, n: int) -> list[Square]:
    if exponent < 0 or n < 1:
        raise ValueError(
            "a modular power needs an exponent from 0 up and a modulus from 1 up"
        )
    result, read, steps = 1 % n, 0, []
    for bit in map(int, f"{exponent:b}" if exponent else ""):
        result = result * result % n
        if bit:
            result = result * base % n
        read = 2 * read + bit
        steps.append(Square(bit, read, result))
    return steps


def power(base: int, exponent: int, n: int) -> int:
    """base^exponent modulo n by square-and-multiply: at most two products for each bit of the exponent."""
    steps = power_steps(base, exponent, n)
    return steps[-1].result if steps else 1 % n


def products(exponent: int) -> int:
    """How many products the power takes. The first bit needs none: it only copies the base."""
    return max(0, exponent.bit_length() + exponent.bit_count() - 2)


def remainder(residues: Sequence[int], moduli: Sequence[int]) -> tuple[int, int]:
    """The Chinese remainder theorem: the one x below the product of the moduli with each residue, and that product.

    Two equations become one at a time. x = r + m t solves the first for every t, and the second one asks for
    m t = s - r modulo n, which the inverse of m answers when m and n have no common factor.
    """
    x, m = 0, 1
    for s, n in zip(residues, moduli, strict=True):
        x += m * ((s - x) * inverse(m, n) % n)
        m *= n
    return x, m
