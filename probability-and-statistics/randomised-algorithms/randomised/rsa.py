"""RSA keys that security/rsa/rsa.c can read, from primes drawn with Miller-Rabin.

That program reads n, e and c as int, so n has to be below 2^31. Two primes from 2^15 to 46,340, the largest number whose
square is below 2^31, always give a modulus of 31 bits that fits. Such a key is broken in a blink, and that is what the
program does.
"""

from random import Random
from typing import NamedTuple

from randomised.miller_rabin import random_prime

LOW, HIGH = 2**15, 46_340
EXPONENT = 65_537  # a prime above HIGH, so it never divides p - 1


class Key(NamedTuple):
    p: int
    q: int
    tries: int  # odd numbers tested to find both primes
    e: int = EXPONENT

    @property
    def n(self) -> int:
        return self.p * self.q

    @property
    def d(self) -> int:
        return pow(self.e, -1, (self.p - 1) * (self.q - 1))

    def encrypt(self, message: int) -> int:
        return pow(message, self.e, self.n)

    def decrypt(self, ciphertext: int) -> int:
        return pow(ciphertext, self.d, self.n)


def make_key(rng: Random | None = None, rounds: int = 20) -> Key:
    """A key of two different primes of 16 bits."""
    p, tries = random_prime(LOW, HIGH, rng, rounds)
    q = p
    while q == p:
        q, more = random_prime(LOW, HIGH, rng, rounds)
        tries += more
    return Key(p, q, tries)


def make_cases(count: int, rng: Random) -> list[tuple[Key, int]]:
    """Keys, each one with a message below its modulus."""
    cases = []
    for _ in range(count):
        key = make_key(rng)
        cases.append((key, rng.randrange(2, key.n)))
    return cases


def line(key: Key, message: int) -> str:
    """The input of rsa.c: the modulus, the public exponent and the ciphertext."""
    return f"{key.n} {key.e} {key.encrypt(message)}"
