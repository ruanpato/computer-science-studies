"""A Bloom filter: a set that takes a few bits for each item, and sometimes says yes to what it never saw.

It is an array of m bits. Adding a key turns on the k bits that its hash points to. A key may be in the set when its k
bits are on. A key that was added always passes. Another one passes when its bits were turned on by others.

The hash functions are part of the format, so that another program, in another language, can read the same bits:

- h is the 64-bit FNV-1a hash of the bytes of the key (RFC 9923), mixed by the last step of MurmurHash3, fmix64;
- a is the lower half of h, and b the upper half with its lowest bit on;
- the k positions are (a + i b) mod m for i from 0 to k - 1;
- bit j of the filter is bit j mod 8, counted from the lowest, of byte j / 8.
"""

import math
from collections.abc import Callable, Iterable

MASK = 2**64 - 1
OFFSET, PRIME = 0xCBF29CE484222325, 0x100000001B3
GOLDEN = 0x9E3779B97F4A7C15  # 2^64 divided by the golden ratio, odd

type Scheme = Callable[[bytes, int, int], list[int]]  # key, bits, hashes -> positions


def fnv1a(data: bytes) -> int:
    """The 64-bit FNV-1a hash."""
    h = OFFSET
    for byte in data:
        h = (h ^ byte) * PRIME & MASK
    return h


def mix(h: int) -> int:
    """fmix64 of MurmurHash3: every bit of the result depends on every bit of h."""
    h = (h ^ h >> 33) * 0xFF51AFD7ED558CCD & MASK
    h = (h ^ h >> 33) * 0xC4CEB9FE1A85EC53 & MASK
    return h ^ h >> 33


def hash64(data: bytes) -> int:
    return mix(fnv1a(data))


def stride(h: int, bits: int, hashes: int) -> list[int]:
    """The positions that the two halves of one 64-bit hash give."""
    a, b = h & 0xFFFFFFFF, h >> 32 | 1
    return [(a + i * b) % bits for i in range(hashes)]


def double(key: bytes, bits: int, hashes: int) -> list[int]:
    """The hash functions of the format above."""
    return stride(hash64(key), bits, hashes)


def separate(key: bytes, bits: int, hashes: int) -> list[int]:
    """Mixes the hash again for each position, so that one says nothing about the next."""
    h = fnv1a(key)
    return [mix(h + i * GOLDEN & MASK) % bits for i in range(hashes)]


def raw(key: bytes, bits: int, hashes: int) -> list[int]:
    """The format above without the mixing step, to show what it is for."""
    return stride(fnv1a(key), bits, hashes)


SCHEMES = {"double": double, "separate": separate, "raw": raw}


class BloomFilter:
    def __init__(self, bits: int, hashes: int, scheme: Scheme = double) -> None:
        if not (1 <= bits <= 2**32 and hashes >= 1):
            raise ValueError(
                "a filter needs from 1 to 2^32 bits and at least one hash function"
            )
        self.bits = bits
        self.hashes = hashes
        self.scheme = scheme
        self.array = bytearray((bits + 7) // 8)

    @classmethod
    def for_items(cls, items: int, rate: float) -> "BloomFilter":
        """The smallest filter whose rate of false positives is this one, by the usual formula."""
        bits = bits_needed(items, rate)
        return cls(bits, best_hashes(bits / items))

    def positions(self, key: bytes) -> list[int]:
        return self.scheme(key, self.bits, self.hashes)

    def add(self, key: bytes) -> None:
        for j in self.positions(key):
            self.array[j >> 3] |= 1 << (j & 7)

    def update(self, keys: Iterable[bytes]) -> None:
        for key in keys:
            self.add(key)

    def __contains__(self, key: bytes) -> bool:
        return all(self.array[j >> 3] >> (j & 7) & 1 for j in self.positions(key))

    @property
    def ones(self) -> int:
        """How many bits are on."""
        return int.from_bytes(self.array, "little").bit_count()


# ---------------------------------------------------------------- the usual formulas


def false_positive_rate(bits: int, items: int, hashes: int) -> float:
    """(1 - (1 - 1/m)^(k n))^k: a bit is off when the k n throws all missed it, and the query needs k bits that are on.

    It treats the k bits as if one said nothing about the others, so it is a little below the truth. laws.exact_rate is the
    exact value.
    """
    off = math.exp(hashes * items * math.log1p(-1 / bits)) if bits > 1 else 0.0
    return (1 - off) ** hashes


def best_hashes(bits_per_item: float) -> int:
    """The k around (m / n) ln 2 with the lower rate. With it about half of the bits are on."""
    ideal = bits_per_item * math.log(2)
    around = {max(1, math.floor(ideal)), max(1, math.ceil(ideal))}
    return min(around, key=lambda k: (1 - math.exp(-k / bits_per_item)) ** k)


def bits_needed(items: int, rate: float) -> int:
    """-n ln(rate) / (ln 2)^2 bits: about 1.44 log2(1 / rate) for each item."""
    if items < 1 or not 0 < rate < 1:
        raise ValueError("a filter needs at least one item and a rate between 0 and 1")
    return math.ceil(-items * math.log(rate) / math.log(2) ** 2)
