"""The Bloom filter: its hash functions, its bits, no false negative, and the exact law of the false positives."""

import math
import unittest
from fractions import Fraction
from random import Random

import numpy as np
from scipy import stats

from randomised import bloom, laws, report


class Format(unittest.TestCase):
    def test_the_hash_of_the_rfc(self) -> None:
        """The offset basis and two of the test vectors of RFC 9923 for the 64-bit FNV-1a."""
        self.assertEqual(bloom.fnv1a(b""), 0xCBF29CE484222325)
        self.assertEqual(bloom.fnv1a(b"a"), 0xAF63DC4C8601EC8C)
        self.assertEqual(bloom.fnv1a(b"foobar"), 0x85944171F73967E8)

    def test_the_mixing_step_loses_nothing(self) -> None:
        """Its three shifts and its two products can be undone, so two hashes never become one."""

        def unmix(h: int) -> int:
            h ^= h >> 33
            for factor in (0xC4CEB9FE1A85EC53, 0xFF51AFD7ED558CCD):
                h = h * pow(factor, -1, 2**64) % 2**64
                h ^= h >> 33
            return h

        rng = Random(11)
        for _ in range(2000):
            h = rng.getrandbits(64)
            self.assertEqual(unmix(bloom.mix(h)), h)

    def test_the_small_filter_of_the_readme(self) -> None:
        """The hashes, the positions and the bytes that another implementation of the format has to reach."""
        keys = ("pastel", "coxinha", "pamonha", "brigadeiro")
        one, rows = report.bits_rows(keys, 32, 3)
        expected = [
            ("pastel", 0x132D2C2FC4AF358C, [12, 27, 10]),
            ("coxinha", 0x582E3812BE178D4C, [12, 31, 18]),
            ("pamonha", 0xBD07C60DF20574FC, [28, 9, 22]),
            ("brigadeiro", 0x5EB4DCFBB4326143, [3, 30, 25]),
        ]
        self.assertEqual(rows, expected)
        self.assertEqual(one.array.hex(" "), "08 16 44 da")
        self.assertEqual(one.ones, 11)
        self.assertIn(b"pudim", one)
        self.assertNotIn(b"quibe", one)

    def test_the_halves_of_the_hash(self) -> None:
        """The first position is the lower half, and the step is the upper half made odd."""
        h = 0x00000004_0000000B
        self.assertEqual(bloom.stride(h, 1000, 4), [11, 16, 21, 26])

    def test_impossible_filters(self) -> None:
        for bits, hashes in ((0, 1), (8, 0), (2**32 + 1, 1)):
            with self.assertRaisesRegex(ValueError, "at least one hash function"):
                bloom.BloomFilter(bits, hashes)
        with self.assertRaisesRegex(ValueError, "between 0 and 1"):
            bloom.BloomFilter.for_items(10, 1.5)


class Promises(unittest.TestCase):
    def test_no_false_negative(self) -> None:
        """300 filters of random sizes and schemes never forget a key, not even the ones that are almost full."""
        rng = Random(12)
        for case in range(300):
            scheme = list(bloom.SCHEMES.values())[case % 3]
            one = bloom.BloomFilter(rng.randrange(1, 400), rng.randrange(1, 9), scheme)
            keys = [rng.randbytes(rng.randrange(12)) for _ in range(rng.randrange(80))]
            one.update(keys)
            self.assertTrue(all(key in one for key in keys))

    def test_an_empty_filter_lets_nobody_in(self) -> None:
        one = bloom.BloomFilter(64, 3)
        self.assertFalse(any(key in one for key in report.guests(1000)))

    def test_the_rate(self) -> None:
        """50,000 strangers at the door of filters with 1,000 keys and 2 to 16 bits for each: the share that passes is
        inside the interval of one failure in a million, with both ways to make the positions."""
        sizes = (2, 4, 6, 8, 10, 12, 16)
        for scheme in ("double", "separate"):
            for check, hashes, formula in report.bloom_checks(
                1000, sizes, 50_000, scheme
            ):
                self.assertTrue(check.ok, (scheme, check))
                if hashes > 1:
                    self.assertLess(formula, check.expected)

    def test_the_rate_that_was_asked_for(self) -> None:
        """A filter made for 1% has the size and the number of hashes that bring the formula there."""
        for items, rate in ((1000, 0.01), (500, 0.05), (3000, 0.001)):
            one = bloom.BloomFilter.for_items(items, rate)
            found = bloom.false_positive_rate(one.bits, items, one.hashes)
            self.assertAlmostEqual(found / rate, 1, delta=0.02)


class Laws(unittest.TestCase):
    def test_the_bits_that_are_on(self) -> None:
        """The law of the number of ones against counting with the Stirling numbers of the second kind: t throws hit
        exactly x of m bits in C(m, x) x! S(t, x) of the m^t ways."""
        for bits, throws in ((5, 4), (12, 20), (30, 15)):
            row = [1]
            for _ in range(throws):
                stay, new = [*row, 0], [0, *row]
                row = [x * stay[x] + new[x] for x in range(len(new))]
            law = laws.occupancy(bits, throws)
            for x in range(min(bits, throws) + 1):
                ways = math.comb(bits, x) * math.factorial(x) * row[x]
                self.assertAlmostEqual(law[x], float(Fraction(ways, bits**throws)), 13)

    def test_the_exact_rate(self) -> None:
        """A filter of 2 bits, one key and 2 hashes: both throws hit the same bit in half of the cases, and the stranger
        then passes with probability 1 / 4, so the rate is 5 / 8. The usual formula says 9 / 16."""
        self.assertAlmostEqual(laws.exact_rate(2, 1, 2), 5 / 8, 14)
        self.assertAlmostEqual(bloom.false_positive_rate(2, 1, 2), 9 / 16, 14)
        self.assertEqual(bloom.false_positive_rate(1, 1, 2), 1)

    def test_the_law_of_the_count(self) -> None:
        """The false positives of one filter are a mixture of binomials, and SciPy gives the same one."""
        bits, items, hashes, queries = 40, 8, 3, 25
        law = laws.occupancy(bits, items * hashes)
        found = dict(laws.false_positive_law(bits, items, hashes, queries))
        self.assertAlmostEqual(sum(found.values()), 1, 12)
        for count, probability in found.items():
            p = (np.arange(bits + 1) / bits) ** hashes
            expected = float(law @ stats.binom.pmf(count, queries, p))
            self.assertAlmostEqual(probability, expected, 13)

    def test_the_best_number_of_hashes(self) -> None:
        """No other k has a lower rate in the formula, for 1 to 24 bits for each key."""
        for bits_per_item in range(1, 25):
            rates = {
                k: bloom.false_positive_rate(10_000 * bits_per_item, 10_000, k)
                for k in range(1, 30)
            }
            best = bloom.best_hashes(bits_per_item)
            self.assertEqual(best, min(rates, key=rates.__getitem__))

    def test_two_halves_are_not_ideal(self) -> None:
        """With 10 keys the double scheme lets in a third more than ideal hashes, and with 1,000 keys and 8 bits for each
        the difference is below 3%. Mixing again for each position has no excess of that size."""
        rng = np.random.default_rng(2026)
        small = laws.excess((80, 10, 6), 400, 5000, rng)
        large = laws.excess((8000, 1000, 6), 100, 20_000, rng)
        self.assertGreater(small["double"].ratio, 1.25)
        self.assertLess(abs(small["separate"].ratio - 1), 0.15)
        self.assertLess(abs(large["double"].ratio - 1), 0.03)

    def test_a_law_that_would_take_too_long(self) -> None:
        with self.assertRaisesRegex(ValueError, "too large"):
            laws.exact_rate(10**6, 10**5, 7)


if __name__ == "__main__":
    unittest.main()
