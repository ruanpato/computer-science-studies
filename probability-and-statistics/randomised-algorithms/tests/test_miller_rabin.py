"""Miller-Rabin against trial division, against the numbers that deceive other tests, and against its own error."""

import math
import unittest
from fractions import Fraction
from random import Random

from randomised import exhaustive, miller_rabin, report, rsa
from randomised.chance import even_counts


def odd_composites(limit: int) -> list[int]:
    return [n for n in range(9, limit, 2) if not miller_rabin.trial_division(n)[0]]


class AgainstTrialDivision(unittest.TestCase):
    def test_the_fixed_bases(self) -> None:
        """They agree with trial division on every number from 0 to 60,000, and around the first limits of PROVEN."""
        numbers = [*range(60_000)]
        for limit, _ in miller_rabin.PROVEN[:4]:
            numbers += range(limit - 20, limit + 20)
        for n in numbers:
            expected = miller_rabin.trial_division(n)[0]
            self.assertEqual(miller_rabin.is_prime(n), expected, n)

    def test_random_bases(self) -> None:
        """20 rounds agree with trial division below 30,000. A composite would slip through with the probability that its
        liars give, and over all of them it adds up to less than one in a million."""
        rng = Random(2026)
        for n in range(30_000):
            found = miller_rabin.miller_rabin(n, 20, rng).prime
            self.assertEqual(found, miller_rabin.trial_division(n)[0], n)
        slip = sum(miller_rabin.fooled(n) ** 20 for n in odd_composites(30_000))
        self.assertLess(slip, 1e-6)

    def test_larger_numbers(self) -> None:
        """Primes of Mersenne pass with the fixed bases and with random ones, and 2^67 - 1, which looks like one of them,
        does not."""
        rng = Random(6)
        for power in (31, 61):
            self.assertTrue(miller_rabin.is_prime(2**power - 1))
        for power in (89, 107, 127):
            self.assertTrue(miller_rabin.miller_rabin(2**power - 1, 20, rng).prime)
        self.assertEqual(193_707_721 * 761_838_257_287, 2**67 - 1)
        self.assertFalse(miller_rabin.is_prime(2**67 - 1))

    def test_beyond_what_is_proven(self) -> None:
        with self.assertRaisesRegex(ValueError, "only proven below 3,317,044"):
            miller_rabin.is_prime(miller_rabin.LIMIT)

    def test_zero_rounds_prove_nothing(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least one round"):
            miller_rabin.miller_rabin(9, 0)


class Deceivers(unittest.TestCase):
    def test_carmichael_numbers(self) -> None:
        """Korselt's criterion finds the Carmichael numbers that the OEIS lists (A002997). Fermat's test accepts every base
        without a common factor, and the fixed bases and 20 random rounds reject them all."""
        listed = [561, 1105, 1729, 2465, 2821, 6601, 8911, 10_585, 15_841, 29_341]
        found = [n for n in range(3, 30_000, 2) if miller_rabin.is_carmichael(n)]
        self.assertEqual(found, listed)
        rng = Random(7)
        for n in listed:
            totient = math.prod(p - 1 for p in miller_rabin.factors(n))
            self.assertEqual(miller_rabin.fermat_liars(n), totient)
            self.assertFalse(miller_rabin.is_prime(n))
            self.assertFalse(miller_rabin.miller_rabin(n, 20, rng).prime)

    def test_strong_pseudoprimes(self) -> None:
        """Each limit of PROVEN is a composite that deceives all the bases of its row, and the next row or 20 random bases
        give it away."""
        rng = Random(8)
        for limit, bases in miller_rabin.PROVEN:
            with self.subTest(limit=limit):
                self.assertFalse(any(miller_rabin.is_witness(limit, a) for a in bases))
                verdict = miller_rabin.miller_rabin(limit, 20, rng)
                self.assertFalse(verdict.prime)
                self.assertTrue(miller_rabin.is_witness(limit, verdict.witness))
                if limit < miller_rabin.LIMIT:
                    self.assertFalse(miller_rabin.is_prime(limit))

    def test_the_first_limits_are_the_first(self) -> None:
        """No smaller composite deceives base 2, nor the bases 2 and 3: every odd composite below was tried."""
        for limit, bases in miller_rabin.PROVEN[:2]:
            prime = bytearray([1]) * limit
            for p in range(3, math.isqrt(limit) + 1, 2):
                if prime[p]:
                    prime[p * p :: 2 * p] = bytes(len(range(p * p, limit, 2 * p)))
            for n in range(5, limit, 2):
                if not prime[n]:
                    self.assertTrue(any(miller_rabin.is_witness(n, a) for a in bases))


class Liars(unittest.TestCase):
    def test_every_base(self) -> None:
        """The formulas of the liars count what trying every base finds, for every odd composite below 1,500."""
        for n in odd_composites(1500):
            strong = sum(not miller_rabin.is_witness(n, a) for a in range(1, n))
            fermat = sum(pow(a, n - 1, n) == 1 for a in range(1, n))
            self.assertEqual(miller_rabin.strong_liars(n), strong, n)
            self.assertEqual(miller_rabin.fermat_liars(n), fermat, n)

    def test_never_more_than_a_quarter(self) -> None:
        """The bound of Rabin holds for every odd composite below 60,000, and 9 is the only one that reaches it."""
        equal = []
        for n in odd_composites(60_000):
            liars = miller_rabin.strong_liars(n)
            self.assertLessEqual(4 * liars, n - 1, n)
            if 4 * liars == n - 1:
                equal.append(n)
        self.assertEqual(equal, [9])

    def test_the_test_is_fooled_as_often_as_the_formula_says(self) -> None:
        """1, 2 and 3 rounds on four composites, 20,000 times each."""
        for n in (91, 561, 2047, 88_831):
            for check in report.fooled_checks(n, 20_000, 2026):
                self.assertTrue(check.ok, check)

    def test_the_bases_that_are_drawn(self) -> None:
        """One round on 91, with every base that can be drawn: it is fooled with probability 16 / 88 exactly."""
        law = exhaustive.law(lambda s: miller_rabin.miller_rabin(91, 1, s).prime)
        self.assertEqual(law[True], Fraction(16, 88))
        self.assertAlmostEqual(float(law[True]), miller_rabin.fooled(91), 15)

    def test_what_passing_means(self) -> None:
        """The share of composites among the numbers that pass two rounds, counted base by base from 101 to 399."""
        primes = [n for n in range(101, 400, 2) if miller_rabin.trial_division(n)[0]]
        passing = 0.0
        for n in odd_composites(400):
            if n > 100:
                passed = sum(not miller_rabin.is_witness(n, a) for a in range(2, n - 1))
                passing += (passed / (n - 3)) ** 2
        expected = passing / (passing + len(primes))
        self.assertAlmostEqual(miller_rabin.composite_share(101, 399, 2), expected, 14)
        with self.assertRaisesRegex(ValueError, "nothing between"):
            miller_rabin.composite_share(24, 24, 1)

    def test_the_error_of_a_verdict(self) -> None:
        self.assertEqual(miller_rabin.Verdict(True, 5).error, 4**-5)
        self.assertEqual(miller_rabin.Verdict(False, 5, 2).error, 0)
        self.assertEqual(miller_rabin.miller_rabin(2, 5), miller_rabin.Verdict(True, 0))


class Costs(unittest.TestCase):
    def test_the_products_of_a_round(self) -> None:
        """The formula against a round that multiplies by itself and counts."""
        rng = Random(9)
        for _ in range(500):
            n = rng.randrange(5, 10**9) | 1
            base = rng.randrange(2, n - 1)
            _, d = miller_rabin.decompose(n)
            power, count = base, 0
            for bit in bin(d)[3:]:
                power, count = power * power % n, count + 1
                if bit == "1":
                    power, count = power * base % n, count + 1
            self.assertEqual(power, pow(base, d, n))
            count += len(miller_rabin.sequence(n, base)) - 1
            self.assertEqual(miller_rabin.multiplications(n, base), count)

    def test_the_divisions_of_a_prime(self) -> None:
        """One by 2, and one by each odd number from 3 up to the square root."""
        for n in (7, 101, 46_337):
            divisions = (math.isqrt(n) + 1) // 2
            self.assertEqual(miller_rabin.trial_division(n), (True, divisions))


class Primes(unittest.TestCase):
    def test_every_prime_has_the_same_chance(self) -> None:
        """14,000 primes drawn from 3 to 50: each of the 14 comes out about 1,000 times."""
        rng = Random(2026)
        primes = [n for n in range(3, 51) if miller_rabin.is_prime(n)]
        draws = [miller_rabin.random_prime(3, 50, rng)[0] for _ in range(14_000)]
        self.assertEqual(sorted(set(draws)), primes)
        counts = [draws.count(p) for p in primes]
        self.assertTrue(even_counts("primes", counts, 14_000, 1 / 14).ok, counts)

    def test_where_there_is_nothing_to_find(self) -> None:
        cases = (
            (24, 28, "no prime was found"),
            (24, 24, "no odd number"),
            (-9, 1, "no odd number"),
        )
        for low, high, text in cases:
            with self.assertRaisesRegex(ValueError, text):
                miller_rabin.random_prime(low, high, Random(1))

    def test_without_a_seed(self) -> None:
        """The operating system gives the random numbers, and the answer is right anyway."""
        prime, _ = miller_rabin.random_prime(10**11, 10**12)
        self.assertTrue(miller_rabin.is_prime(prime))
        self.assertFalse(miller_rabin.miller_rabin(561, 20).prime)

    def test_the_keys(self) -> None:
        """500 keys have primes of 16 bits and a modulus of 31, and every message comes back."""
        for key, message in rsa.make_cases(500, Random(10)):
            for prime in (key.p, key.q):
                self.assertTrue(miller_rabin.trial_division(prime)[0])
                self.assertEqual(prime.bit_length(), 16)
            self.assertNotEqual(key.p, key.q)
            self.assertEqual(key.n.bit_length(), 31)
            c = key.encrypt(message)
            self.assertEqual(key.decrypt(c), message)
            self.assertEqual(rsa.line(key, message), f"{key.n} {key.e} {c}")


if __name__ == "__main__":
    unittest.main()
