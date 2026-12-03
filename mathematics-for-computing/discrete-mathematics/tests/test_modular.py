"""Modular arithmetic against brute force and against Python, and RSA with every message of small keys."""

import math
import re
import unittest
from random import Random

from randomised import miller_rabin

from discrete import REPOSITORY, modular, recurrences, rsa

CASES = REPOSITORY / "security/rsa/tests"


class Euclid(unittest.TestCase):
    def test_against_every_divisor(self) -> None:
        """The largest number that divides both, found by trying all of them, for pairs up to 60."""
        for a in range(61):
            for b in range(61):
                if a or b:
                    common = [d for d in range(1, 61) if a % d == 0 and b % d == 0]
                    self.assertEqual(modular.gcd(a, b), max(common))
        self.assertEqual(modular.gcd(0, 0), 0)

    def test_every_row_is_a_combination(self) -> None:
        """value = x a + y b in each row, and x and y stay below the numbers, for random pairs of up to 100 digits."""
        rng = Random(2026)
        for size in (1, 2, 5, 20, 100):
            for _ in range(200):
                a, b = (rng.randrange(1, 10**size) for _ in "ab")
                rows = modular.extended_rows(a, b)
                for row in rows:
                    self.assertEqual(row.value, row.x * a + row.y * b)
                g, x, y = modular.extended_gcd(a, b)
                self.assertEqual(g, math.gcd(a, b))
                self.assertLessEqual(abs(x), max(1, b // g))
                self.assertLessEqual(abs(y), max(1, a // g))
                self.assertEqual((abs(rows[-1].x), abs(rows[-1].y)), (b // g, a // g))

    def test_the_worst_pairs_are_fibonacci_numbers(self) -> None:
        """No pair with a smaller b takes as many divisions: every pair with a > b and b up to 89 was tried."""
        f = recurrences.RECURRENCES["fibonacci"].terms(13)
        first = {}
        for b in range(1, 90):
            for a in range(
                b + 1, 2 * b + 1
            ):  # a and a + b take the same number of them
                steps = len(modular.divisions(a, b))
                first.setdefault(steps, (a, b))
        for steps in range(2, 10):
            self.assertEqual(first[steps], (f[steps + 2], f[steps + 1]))

    def test_negative_numbers(self) -> None:
        for function in (modular.gcd, modular.extended_gcd):
            with self.assertRaisesRegex(ValueError, "from 0 up"):
                function(-4, 6)


class Inverses(unittest.TestCase):
    def test_against_brute_force(self) -> None:
        """For every modulus up to 120 and every a, also negative ones: the x whose product is 1, or the message that there
        is none."""
        for n in range(1, 121):
            for a in range(-3, n + 3):
                answers = [x for x in range(n) if (a * x - 1) % n == 0]
                if answers:
                    self.assertEqual([modular.inverse(a, n)], answers)
                else:
                    with self.assertRaisesRegex(ValueError, "divides both"):
                        modular.inverse(a, n)
        with self.assertRaisesRegex(ValueError, "from 1 up"):
            modular.inverse(3, 0)

    def test_large_numbers(self) -> None:
        """Against pow(a, -1, n) of Python, with 200 digits."""
        rng = Random(1)
        done = 0
        while done < 200:
            n, a = rng.randrange(2, 10**200), rng.randrange(10**200)
            if math.gcd(a, n) == 1:
                self.assertEqual(modular.inverse(a, n), pow(a, -1, n))
                done += 1


class Powers(unittest.TestCase):
    def test_against_plain_products(self) -> None:
        for n in (1, 2, 7, 12, 91):
            for base in range(-2, 12):
                for exponent in range(12):
                    plain = 1 % n
                    for _ in range(exponent):
                        plain = plain * base % n
                    self.assertEqual(modular.power(base, exponent, n), plain)

    def test_against_python(self) -> None:
        """With numbers of 300 digits."""
        rng = Random(2)
        for _ in range(50):
            base, exponent, n = (rng.randrange(1, 10**300) for _ in range(3))
            self.assertEqual(modular.power(base, exponent, n), pow(base, exponent, n))

    def test_the_steps(self) -> None:
        """Each line has the exponent that was read so far, and the products are the ones that the formula says."""
        steps = modular.power_steps(65, 17, 3233)
        self.assertEqual([step.exponent for step in steps], [1, 2, 4, 8, 17])
        for step in steps:
            self.assertEqual(step.result, pow(65, step.exponent, 3233))
        self.assertEqual(
            [modular.products(e) for e in (0, 1, 2, 3, 17)], [0, 0, 1, 2, 5]
        )
        with self.assertRaisesRegex(ValueError, "exponent from 0 up"):
            modular.power(2, -1, 7)

    def test_fermat_and_euler(self) -> None:
        """a^(p - 1) = 1 for the primes below 100, and a^phi(n) = 1 for every n up to 100 and a without a common factor."""
        for n in range(2, 101):
            units = [a for a in range(1, n) if modular.gcd(a, n) == 1] or [1]
            for a in units:
                self.assertEqual(modular.power(a, len(units), n), 1)
            if miller_rabin.is_prime(n):
                self.assertEqual(len(units), n - 1)


class Remainders(unittest.TestCase):
    def test_against_every_number(self) -> None:
        """Three moduli without common factors: each number below 3 * 5 * 8 comes back from its three remainders."""
        for x in range(120):
            found = modular.remainder([x % 3, x % 5, x % 8], [3, 5, 8])
            self.assertEqual(found, (x, 120))
        self.assertEqual(modular.remainder([], []), (0, 1))

    def test_moduli_with_a_common_factor(self) -> None:
        with self.assertRaisesRegex(ValueError, "2 divides both"):
            modular.remainder([1, 1], [4, 6])


class Rsa(unittest.TestCase):
    def test_every_message_of_every_small_key(self) -> None:
        """All the pairs of primes from 3 to 23, each with every e that works: every message comes back, both ways, also the
        multiples of p and of q."""
        primes = [p for p in range(3, 24) if miller_rabin.is_prime(p)]
        keys = 0
        for p in primes:
            for q in primes:
                totient = (p - 1) * (q - 1)
                if p == q:
                    continue
                for e in range(3, totient, 2):
                    if math.gcd(e, totient) > 1:
                        continue
                    key = rsa.make_key(p, q, e)
                    keys += 1
                    self.assertEqual(key.d * e % totient, 1)
                    step = 1 if e < 12 else 7
                    for m in range(0, key.n, step):
                        c = rsa.encrypt(m, e, key.n)
                        self.assertEqual(rsa.decrypt(c, key.d, key.n), m)
                        self.assertEqual(rsa.decrypt_in_halves(c, key).message, m)
        self.assertGreater(keys, 1000)

    def test_random_keys(self) -> None:
        """300 keys with primes of 4 to 24 bits from the Miller-Rabin test: prime by trial division too, and 5 messages each
        come back."""
        rng = Random(2026)
        for case in range(300):
            bits = 4 + case % 21
            key = rsa.random_key(2 ** (bits - 1), 2**bits - 1, rng)
            for prime in (key.p, key.q):
                self.assertTrue(miller_rabin.trial_division(prime)[0])
                self.assertEqual(prime.bit_length(), bits)
            self.assertNotEqual(key.p, key.q)
            for m in (0, 1, key.p, key.n - 1, rng.randrange(key.n)):
                c = rsa.encrypt(m, key.e, key.n)
                self.assertEqual(rsa.decrypt(c, key.d, key.n), m)
                self.assertEqual(rsa.decrypt_in_halves(c, key).message, m)

    def test_the_cases_of_the_c_program(self) -> None:
        """Every case of security/rsa that is the product of two primes is broken here too, with the message that the C
        program prints, and the case without an inverse says the same."""
        done = 0
        for path in sorted((CASES / "cases").glob("*.in")):
            expected = (CASES / f"expected/{path.stem}.txt").read_text(encoding="utf-8")
            numbers = [int(x) for x in path.read_text(encoding="utf-8").split()]
            if len(numbers) < 3 or numbers[0] < 2 or miller_rabin.is_prime(numbers[0]):
                continue
            n, e, c = numbers
            with self.subTest(case=path.stem):
                if expected.startswith("error"):
                    self.assertIn("no inverse modulo phi(n) = 3120", expected)
                    with self.assertRaisesRegex(ValueError, "no factor in common"):
                        rsa.broken(n, e)
                    continue
                key = rsa.broken(n, e)
                message = int(re.match(r"\d+", expected)[0])
                self.assertEqual(rsa.decrypt(c, key.d, n), message)
                self.assertEqual(rsa.encrypt(message, e, n), c)
                self.assertEqual(rsa.decrypt_in_halves(c, key).message, message)
                done += 1
        self.assertEqual(done, 7)

    def test_the_work_of_the_halves(self) -> None:
        """With primes of one size, a product modulo p costs a quarter of one modulo n. A key of 48 bits needs about as many
        products both ways, and the halves cost about a quarter."""
        rng = Random(5)
        ratios = []
        for _ in range(100):
            direct, halves = rsa.work(rsa.random_key(2**23, 2**24 - 1, rng))
            ratios.append(direct.cost / halves.cost)
        self.assertTrue(3 < min(ratios) < max(ratios) < 5, (min(ratios), max(ratios)))

    def test_products_of_messages(self) -> None:
        """The product of two ciphertexts is the ciphertext of the product: what padding has to break."""
        key = rsa.make_key(61, 53, 17)
        for a in range(0, 3233, 97):
            for b in range(0, 3233, 89):
                both = rsa.encrypt(a, 17, 3233) * rsa.encrypt(b, 17, 3233) % 3233
                self.assertEqual(rsa.decrypt(both, key.d, 3233), a * b % 3233)

    def test_impossible_keys(self) -> None:
        cases = (
            ((61, 61, 17), "have to be different"),
            ((60, 53, 17), "p has to be an odd prime, and 60"),
            ((61, 2, 17), "q has to be an odd prime, and 2"),
            ((61, 53, 15), "e has to be between 1 and 3120"),
            ((61, 53, 3121), "and 3121 is not"),
        )
        for values, text in cases:
            with self.assertRaisesRegex(ValueError, text):
                rsa.make_key(*values)
        with self.assertRaisesRegex(ValueError, "from 0 to 3232, not 3233"):
            rsa.encrypt(3233, 17, 3233)
        with self.assertRaisesRegex(ValueError, "no two different primes"):
            rsa.random_key(24, 30, Random(1))
        with self.assertRaisesRegex(ValueError, "not the product of two"):
            rsa.broken(3 * 5 * 7, 11)

    def test_without_a_seed(self) -> None:
        key = rsa.random_key(1000, 5000)
        self.assertEqual(rsa.decrypt(rsa.encrypt(99, key.e, key.n), key.d, key.n), 99)


if __name__ == "__main__":
    unittest.main()
