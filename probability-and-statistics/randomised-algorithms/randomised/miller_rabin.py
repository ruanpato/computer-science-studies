"""The Miller-Rabin primality test, the numbers that deceive it, and primes drawn at random.

Write n - 1 = 2^s d with d odd. If n is prime, then for every base a the sequence a^d, a^(2d), a^(4d), ..., modulo n,
either starts at 1 or reaches n - 1 before its s-th term: modulo a prime, only 1 and n - 1 have square 1. A base whose
sequence does neither is a witness, and proves that n is composite. A base that fails to show it is a strong liar, and at
most a quarter of the bases of a composite are liars.
"""

import math
from random import Random, SystemRandom
from typing import NamedTuple

# The first bases, which leave no strong pseudoprime below the limit: the smallest number that deceives all of them.
# 2,047 to 25,326,001: Pomerance, Selfridge and Wagstaff, 1980; up to 341,550,071,728,321: Jaeschke, 1993; the next one:
# Jiang and Deng, 2014; the last two: Sorenson and Webster, 2016. All of them are in the sequence A014233 of the OEIS.
PROVEN = (
    (2_047, (2,)),
    (1_373_653, (2, 3)),
    (25_326_001, (2, 3, 5)),
    (3_215_031_751, (2, 3, 5, 7)),
    (2_152_302_898_747, (2, 3, 5, 7, 11)),
    (3_474_749_660_383, (2, 3, 5, 7, 11, 13)),
    (341_550_071_728_321, (2, 3, 5, 7, 11, 13, 17)),
    (3_825_123_056_546_413_051, (2, 3, 5, 7, 11, 13, 17, 19, 23)),
    (318_665_857_834_031_151_167_461, (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)),
    (
        3_317_044_064_679_887_385_961_981,
        (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41),
    ),
)
LIMIT = PROVEN[-1][0]


class Verdict(NamedTuple):
    """What the test found: a witness of a composite, or a number that passed some rounds."""

    prime: bool
    rounds: int  # how many bases were tried
    witness: int | None = None

    @property
    def error(self) -> float:
        """The most that a composite passes this many random rounds; 0 when a witness was found."""
        return 0.25**self.rounds if self.prime and self.rounds else 0.0


def decompose(n: int) -> tuple[int, int]:
    """s and d with n - 1 = 2^s d and d odd."""
    s = ((n - 1) & (1 - n)).bit_length() - 1
    return s, (n - 1) >> s


def sequence(n: int, base: int) -> list[int]:
    """base^d, base^(2d), ..., modulo n: s terms at most, and it stops where the test does."""
    s, d = decompose(n)
    terms = [pow(base, d, n)]
    while terms[-1] not in (1, n - 1) and len(terms) < s:
        terms.append(terms[-1] * terms[-1] % n)
    return terms


def is_witness(n: int, base: int) -> bool:
    """The base proves that the odd number n is composite."""
    terms = sequence(n, base)
    return terms[-1] != n - 1 and terms[0] != 1


def small(n: int) -> bool | None:
    """The answer for what needs no test: numbers below 5 and even ones."""
    if n < 2:
        return False
    if n < 4:
        return True
    return False if n % 2 == 0 else None


def miller_rabin(n: int, rounds: int, rng: Random | None = None) -> Verdict:
    """Tries this many bases, drawn from 2 to n - 2. A prime always passes; a composite, with probability 4^-rounds at
    most.

    Without a generator, the bases come from the operating system, and nobody can prepare a composite for them.
    """
    if rounds < 1:
        raise ValueError("the test needs at least one round")
    known = small(n)
    if known is not None:
        return Verdict(known, 0)
    rng = rng or SystemRandom()
    for done in range(1, rounds + 1):
        base = rng.randrange(2, n - 1)
        if is_witness(n, base):
            return Verdict(False, done, base)
    return Verdict(True, rounds)


def is_prime(n: int) -> bool:
    """The right answer below LIMIT, from the fixed bases of PROVEN."""
    if n >= LIMIT:
        raise ValueError(f"the fixed bases are only proven below {LIMIT:,}")
    known = small(n)
    if known is not None:
        return known
    bases = next(bases for limit, bases in PROVEN if n < limit)
    return not any(is_witness(n, base) for base in bases if base % n)


def random_prime(
    low: int, high: int, rng: Random | None = None, rounds: int = 20
) -> tuple[int, int]:
    """A prime from low to high, each one with the same probability, and how many odd numbers were tried.

    About one odd number in ln(high) / 2 is prime, so the search gives up only where there is nothing to find.
    """
    rng = rng or SystemRandom()
    first, last = low | 1, high - (high % 2 == 0)
    if first < 3 or last < first:
        raise ValueError(f"there is no odd number from 3 up between {low} and {high}")
    for tries in range(1, 100 * high.bit_length() + 1):
        candidate = first + 2 * rng.randrange((last - first) // 2 + 1)
        if miller_rabin(candidate, rounds, rng).prime:
            return candidate, tries
    raise ValueError(f"no prime was found between {low} and {high}")


# ---------------------------------------------------------------- trial division and factors


def trial_division(n: int) -> tuple[bool, int]:
    """Whether n is prime, and how many divisions it took: by 2, and by the odd numbers up to the square root."""
    if n < 2:
        return False, 0
    if n < 4:
        return True, 0
    divisions = 1
    if n % 2 == 0:
        return False, divisions
    divisor = 3
    while divisor * divisor <= n:
        divisions += 1
        if n % divisor == 0:
            return False, divisions
        divisor += 2
    return True, divisions


def multiplications(n: int, base: int) -> int:
    """The modular multiplications of one round: square-and-multiply for base^d, and the squares that follow."""
    _, d = decompose(n)
    power = d.bit_length() + d.bit_count() - 2
    return power + len(sequence(n, base)) - 1


def factors(n: int) -> dict[int, int]:
    """The primes of n and their exponents, by trial division."""
    found: dict[int, int] = {}
    divisor = 2
    while divisor * divisor <= n:
        while n % divisor == 0:
            found[divisor] = found.get(divisor, 0) + 1
            n //= divisor
        divisor += 1 + divisor % 2
    if n > 1:
        found[n] = found.get(n, 0) + 1
    return found


# ---------------------------------------------------------------- the liars of a composite


def fermat_liars(n: int) -> int:
    """How many bases from 1 to n - 1 have base^(n - 1) = 1 modulo n: the product of gcd(n - 1, p - 1)."""
    return math.prod(math.gcd(n - 1, p - 1) for p in factors(n))


def strong_liars(n: int) -> int:
    """How many bases from 1 to n - 1 an odd composite n passes, by Monier's formula.

    With n - 1 = 2^s d, r primes in n, and 2^v the largest power of two that divides every p - 1, it is
    (1 + (2^(r v) - 1) / (2^r - 1)) times the product of gcd(d, p - 1).
    """
    _, d = decompose(n)
    primes = factors(n)
    r = len(primes)
    v = min(decompose(p)[0] for p in primes)
    odd = math.prod(math.gcd(d, p - 1) for p in primes)
    return odd * (1 + (2 ** (r * v) - 1) // (2**r - 1))


def fooled(n: int) -> float:
    """The probability that an odd composite passes one round. Bases 1 and n - 1 are liars and are never drawn."""
    return (strong_liars(n) - 2) / (n - 3)


def is_carmichael(n: int) -> bool:
    """Korselt's criterion: composite, without a square factor, and p - 1 divides n - 1 for each prime p of n."""
    primes = factors(n)
    if len(primes) < 2 or max(primes.values()) > 1:
        return False
    return all((n - 1) % (p - 1) == 0 for p in primes)


def composite_share(low: int, high: int, rounds: int) -> float:
    """Of the odd numbers from low to high that pass some rounds, the share that is composite.

    It is not 4^-rounds. That is the probability that a composite passes, and this one also depends on how many
    composites there are for each prime.
    """
    primes = passing = 0.0
    for n in range(max(low, 5) | 1, high + 1, 2):
        if is_prime(n):
            primes += 1
        else:
            passing += fooled(n) ** rounds
    if primes + passing == 0:
        raise ValueError(f"nothing between {low} and {high} can pass")
    return passing / (primes + passing)
