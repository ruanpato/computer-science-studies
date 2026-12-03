"""The numbers, the tables and the charts of the two concept notes and of the README, in both languages."""

import math
import re
import unittest
from itertools import pairwise
from pathlib import Path

from discrete import counting, induction, modular, recurrences, rsa, series

WORK = Path(__file__).resolve().parents[1]
EXPECTED = WORK / "tests/expected"


def read(folder: Path, name: str) -> tuple[str, str]:
    return tuple(
        (folder / f"{name}{end}").read_text(encoding="utf-8")
        for end in (".md", ".pt-BR.md")
    )


COUNTING = read(WORK.parent / "notes", "counting-and-recurrences")
MODULAR = read(WORK.parent / "notes", "modular-arithmetic")
README = read(WORK, "README")


def saved(name: str) -> str:
    return (EXPECTED / name).read_text(encoding="utf-8")


def swapped(text: str) -> str:
    """A number as Portuguese writes it: the comma and the point trade places."""
    return text.replace(",", ";").replace(".", ",").replace(";", ".")


class Documents(unittest.TestCase):
    def assert_says(self, texts: tuple[str, str], *pieces: str) -> None:
        """Both texts have each piece, with the numbers as each language writes them.

        Inside a formula the separators are in braces, which are taken away here.
        """
        for text, language in zip(texts, (str, swapped), strict=True):
            plain = " ".join(re.sub(r"\{([.,])\}", r"\1", text).split())
            for piece in pieces:
                self.assertIn(language(piece), plain)


class Counting(Documents):
    def test_the_counts(self) -> None:
        """The snacks, Pascal's rule, the next permutation and the next group."""
        self.assertEqual((counting.falling(4, 2), counting.binomial(4, 2)), (12, 6))
        self.assertEqual(counting.multichoose(4, 2), 10)
        sums = tuple(counting.binomial(*pair) for pair in ((8, 4), (8, 3), (9, 4)))
        self.assertEqual(sums, (70, 56, 126))
        orders = dict(pairwise(counting.permutations("0123")))
        groups = dict(pairwise(counting.combinations("01234", 3)))
        self.assertEqual(orders[tuple("0321")], tuple("1023"))
        self.assertEqual(groups[tuple("034")], tuple("123"))
        self.assert_says(COUNTING, "`0 3 2 1`", "`1 0 2 3`", "`0 3 4`", "`1 2 3`")
        self.assert_says(COUNTING, f"10! = {counting.factorial(10):,}")

    def test_the_recurrences(self) -> None:
        """The table has every recurrence, and the text its hats and its large term."""
        for name in recurrences.RECURRENCES:
            for text in COUNTING:
                self.assertIn(f"| `{name}` |", text)
        hats = recurrences.RECURRENCES["derangements"].terms(9)[8]
        share = hats / counting.factorial(8)
        self.assert_says(COUNTING, f"{hats:,}", "40,320", f"{100 * share:.1f}%")
        wrong = next(
            n
            for n in range(1, 99)
            if recurrences.derangements_rounded(n) != recurrences.derangements_closed(n)
        )
        self.assert_says(COUNTING, f"$n = {wrong - 1}$", f"$n = {wrong}$")
        large = recurrences.linear_term((1, 1), (0, 1), 5000)
        self.assert_says(COUNTING, f"{len(str(large)):,}")
        self.assertEqual((5000).bit_length(), 13)

    def test_the_stirling_numbers(self) -> None:
        second = recurrences.stirling_second(6)
        self.assertEqual((second[4][2], second[4][1], second[5][2]), (7, 1, 15))
        for texts in (COUNTING, README):
            self.assert_says(texts, "21", "26")

    def test_the_series(self) -> None:
        self.assertEqual(series.fibonacci(6), [0, 1, 1, 2, 3, 5])
        self.assertEqual(series.quotient([1], [1, -2, 1], 4), [1, 2, 3, 4])
        for text in COUNTING:
            self.assertIn("x + x^2 + 2x^3 + 3x^4 + 5x^5", text)

    def test_the_identities(self) -> None:
        """The example of each proof, and the statements that the program checks."""
        column = [counting.binomial(i, 2) for i in range(2, 6)]
        self.assertEqual((column, sum(column)), ([1, 3, 6, 10], 20))
        self.assertEqual(counting.binomial(6, 3), 20)
        self.assertIn("13 * 34 - 21^2", saved("cassini.txt"))
        for name in induction.IDENTITIES:
            self.assert_says(COUNTING, f"`check {name}`")

    def test_the_chart_of_the_regions(self) -> None:
        guess = [2 ** (n - 1) for n in range(1, 9)]
        truth = [induction.regions(n) for n in range(1, 9)]
        for text in COUNTING:
            self.assertIn(f"    line {guess}\n    line {truth}\n", text)

    def test_the_exercises(self) -> None:
        letters = counting.permutations("BANANA")
        self.assertEqual(len(set(letters)), 60)
        self.assertEqual(counting.multichoose(5, 3), 35)
        f = recurrences.RECURRENCES["fibonacci"].terms(40)
        for n in range(1, 38):
            self.assertEqual(sum(f[1 : n + 1]), f[n + 2] - 1)
        self.assertEqual(induction.regions(7), 57)


class Modular(Documents):
    def test_the_rows_of_euclid(self) -> None:
        """The table of 240 and 46, and the one of the inverse of 17."""
        for row in modular.extended_rows(240, 46):
            q = "" if row.quotient is None else f"{row.quotient} "
            cells = f"| {row.value} | {q}| {row.x} | {row.y} |".replace("-", "−")
            self.assert_says(MODULAR, cells)
        self.assertEqual(modular.extended_gcd(17, 3120), (1, -367, 2))
        self.assert_says(MODULAR, "-367 + 3120 = 2753", "46,801 = 15")

    def test_the_cost_of_euclid(self) -> None:
        """Divisions for each decimal digit, from the growth of the Fibonacci numbers."""
        golden = (1 + math.sqrt(5)) / 2
        each = math.log(10) / math.log(golden)
        self.assert_says(MODULAR, f"{each:.1f}", f"{round(600 * each, -2):,.0f}")
        self.assertEqual(len(modular.divisions(89, 55)), 9)

    def test_the_power(self) -> None:
        for step in modular.power_steps(65, 17, 3233):
            row = f"| {step.bit} | {step.exponent} | {step.result:,} |"
            self.assert_says(MODULAR, row)
        self.assertEqual(modular.products(65_537), 17)
        self.assertEqual(modular.products(2**17 - 1), 32)

    def test_the_remainders(self) -> None:
        self.assertEqual(modular.remainder([12, 4], [53, 61]), (65, 3233))
        self.assertEqual(modular.inverse(53, 61), 38)
        self.assert_says(MODULAR, f"{53 * 38:,} = {53 * 38 // 61} \\cdot 61 + 1")
        self.assertEqual(modular.remainder([2, 3, 7], [3, 5, 8]), (23, 120))
        units = [a for a in range(12) if modular.gcd(a, 12) == 1]
        self.assertEqual(units, [1, 5, 7, 11])
        self.assertEqual([modular.inverse(a, 12) for a in units], units)

    def test_the_key(self) -> None:
        """The numbers of the key, of the two halves and of their work."""
        key = rsa.make_key(61, 53, 17)
        c = rsa.encrypt(65, key.e, key.n)
        half = rsa.decrypt_in_halves(c, key)
        dp, dq, inverse = key.halves
        self.assertEqual((dp, dq, inverse), (53, 49, 38))
        self.assertEqual(half, (4, 12, 1, 65))
        direct, halves = rsa.work(key)
        self.assertEqual((direct.products, halves.products), (15, 15))
        self.assert_says(MODULAR, f"{key.n:,}", f"{key.totient:,}", f"{key.d:,}")
        self.assert_says(MODULAR, f"{direct.cost:,}", f"{halves.cost:,}")
        for text in MODULAR:
            self.assertIn(f'["c mod 61 = {c % 61}"]', text)
            self.assertIn(f'["c mod 53 = {c % 53}"]', text)
            self.assertIn('["45^53 mod 61 = 4"]', text)
            self.assertIn('["34^49 mod 53 = 12"]', text)

    def test_what_is_missing(self) -> None:
        """The product of two ciphertexts, the close primes and the fault in one half."""
        key = rsa.make_key(61, 53, 17)
        six, seven = (rsa.encrypt(m, key.e, key.n) for m in (6, 7))
        both = six * seven % key.n
        self.assertEqual(rsa.decrypt(both, key.d, key.n), 42)
        self.assert_says(MODULAR, f"{six}", f"{seven:,}", f"{both:,}")
        n = 100_160_063
        root = math.isqrt(n) + 1
        self.assertEqual((root, root * root - n), (10_008, 1))
        self.assert_says(MODULAR, f"{n:,} = 10,008^2 - 1^2 = 10,007 \\cdot 10,009")
        wrong = 12 + (5 - 12) * 38 % 61 * 53
        self.assert_says(MODULAR, f"{wrong:,}")
        self.assertEqual(modular.gcd(pow(wrong, 17, key.n) - 2790 + key.n, key.n), 53)

    def test_the_small_exponent(self) -> None:
        """With e = 3 and a message below the cube root of n, the ciphertext is the cube. Two keys with a prime in
        common give it to whoever computes a gcd."""
        key = rsa.make_key(1013, 1019)
        self.assertEqual(key.e, 3)
        self.assertEqual(rsa.encrypt(100, 3, key.n), 100**3)
        self.assertEqual(modular.gcd(61 * 53, 61 * 59), 61)
        small = rsa.make_key(5, 11)
        self.assertEqual((small.e, small.d, rsa.encrypt(9, 3, 55)), (3, 27, 14))


class Readme(Documents):
    def test_the_example(self) -> None:
        for text in README:
            self.assertIn(f"```text\n{saved('rsa.txt')}```", text)

    def test_the_number_of_tests(self) -> None:
        """The README says how many tests there are."""
        files = (WORK / "tests").glob("test_*.py")
        texts = [path.read_text(encoding="utf-8") for path in files]
        count = sum(len(re.findall(r"(?m)^ +def test_", text)) for text in texts)
        self.assertEqual(README[0].count(f"the {count} tests"), 2)
        self.assertEqual(README[1].count(f"os {count} testes"), 2)


if __name__ == "__main__":
    unittest.main()
