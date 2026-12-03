"""A small RSA from the functions of modular.py, to see every number. It protects nothing: the note says what is missing.

The primes come from the Miller-Rabin test of probability-and-statistics/randomised-algorithms.
"""

from random import Random
from typing import NamedTuple

from randomised.miller_rabin import factors, random_prime

from discrete import modular


class Key(NamedTuple):
    """Two primes, the public exponent and everything that follows from them."""

    p: int
    q: int
    e: int

    @property
    def n(self) -> int:
        return self.p * self.q

    @property
    def totient(self) -> int:
        """How many numbers from 1 to n have no factor in common with it."""
        return (self.p - 1) * (self.q - 1)

    @property
    def d(self) -> int:
        """The private exponent: e d = 1 modulo the totient."""
        return modular.inverse(self.e, self.totient)

    @property
    def halves(self) -> tuple[int, int, int]:
        """d modulo p - 1, d modulo q - 1, and the inverse of q modulo p: the private key for the faster decryption."""
        return (
            self.d % (self.p - 1),
            self.d % (self.q - 1),
            modular.inverse(self.q, self.p),
        )


def make_key(p: int, q: int, e: int | None = None) -> Key:
    """Checks the numbers, and takes the smallest e from 3 up that has an inverse when none is given."""
    for name, value in (("p", p), ("q", q)):
        if value < 3 or factors(value) != {value: 1}:
            raise ValueError(f"{name} has to be an odd prime, and {value} is not one")
    if p == q:
        raise ValueError(
            "p and q have to be different: the square root of p^2 gives the key away"
        )
    totient = (p - 1) * (q - 1)
    if e is None:
        e = next(
            (e for e in range(3, totient, 2) if modular.gcd(e, totient) == 1), None
        )
        if e is None:
            raise ValueError(f"no e from 3 up works for p = {p} and q = {q}")
    if not 1 < e < totient or modular.gcd(e, totient) != 1:
        raise ValueError(
            f"e has to be between 1 and {totient}, with no factor in common with it, and {e} is not"
        )
    return Key(p, q, e)


def random_key(low: int, high: int, rng: Random | None = None) -> Key:
    """Two different primes from low to high, found by Miller-Rabin. A pair that has no e is drawn again."""
    for _ in range(1000):
        p, q = (random_prime(low, high, rng)[0] for _ in "pq")
        if p != q and (p - 1) * (q - 1) > 4:
            return make_key(p, q)
    raise ValueError(
        f"there are no two different primes that work from {low} to {high}"
    )


def encrypt(message: int, e: int, n: int) -> int:
    """Needs the public key alone."""
    check(message, n)
    return modular.power(message, e, n)


def decrypt(ciphertext: int, d: int, n: int) -> int:
    check(ciphertext, n)
    return modular.power(ciphertext, d, n)


def check(number: int, n: int) -> None:
    if not 0 <= number < n:
        raise ValueError(f"a message for this key goes from 0 to {n - 1}, not {number}")


class Halves(NamedTuple):
    """The decryption modulo p and modulo q, and how they come together."""

    modulo_p: int
    modulo_q: int
    h: int
    message: int


def decrypt_in_halves(ciphertext: int, key: Key) -> Halves:
    """The same message from two powers with numbers of half the size (Garner's form of the Chinese remainder theorem).

    m = mq + h q has the right remainder by q whatever h is, and by p when h = (mp - mq) / q modulo p.
    """
    check(ciphertext, key.n)
    dp, dq, q_inverse = key.halves
    mp = modular.power(ciphertext % key.p, dp, key.p)
    mq = modular.power(ciphertext % key.q, dq, key.q)
    h = (mp - mq) * q_inverse % key.p
    return Halves(mp, mq, h, mq + h * key.q)


class Work(NamedTuple):
    """The products of a decryption, and their cost as the sum of the squares of the sizes in bits."""

    products: int
    cost: int


def work(key: Key) -> tuple[Work, Work]:
    """What the direct decryption and the one in halves cost, when a product of b bits costs b^2, as by hand."""
    direct = modular.products(key.d)
    dp, dq, _ = key.halves
    p, q = modular.products(dp), modular.products(dq)
    return (
        Work(direct, direct * key.n.bit_length() ** 2),
        Work(p + q, p * key.p.bit_length() ** 2 + q * key.q.bit_length() ** 2),
    )


def broken(n: int, e: int) -> Key:
    """The private key from the public one, by trial division. This is what a small n costs."""
    found = factors(n)
    if len(found) != 2 or set(found.values()) != {1}:
        raise ValueError(f"{n} is not the product of two different primes")
    p, q = found
    return make_key(p, q, e)
