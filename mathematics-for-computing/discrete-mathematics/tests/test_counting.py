"""Counting: each formula against a list of everything that it counts, and the lists against itertools."""

import itertools
import math
import unittest

from discrete import counting


class Listings(unittest.TestCase):
    def test_against_itertools(self) -> None:
        """The four generators give the same things as itertools, in the same order, for up to 6 items."""
        for n in range(7):
            items = "abcdef"[:n]
            found = list(counting.permutations(items))
            self.assertEqual(found, list(itertools.permutations(items)))
            for k in range(n + 2):
                pairs = (
                    (counting.arrangements, itertools.permutations),
                    (counting.combinations, itertools.combinations),
                    (counting.multisets, itertools.combinations_with_replacement),
                )
                for ours, theirs in pairs:
                    with self.subTest(n=n, k=k, name=ours.__name__):
                        self.assertEqual(list(ours(items, k)), list(theirs(items, k)))

    def test_the_splits_of_a_set(self) -> None:
        """Every split has each item once and no empty group, and no two are the same."""
        for n in range(8):
            found = list(counting.set_partitions(range(n)))
            for split in found:
                self.assertTrue(all(split))
                self.assertEqual(sorted(itertools.chain(*split)), list(range(n)))
            shapes = {frozenset(map(frozenset, split)) for split in found}
            self.assertEqual(len(shapes), len(found))
        self.assertEqual(len(list(counting.set_partitions(range(3)))), 5)

    def test_the_round_tables(self) -> None:
        """Following a permutation around each of its tables gives the permutation back."""
        for order in itertools.permutations(range(5)):
            back = {}
            for table in counting.cycles(order):
                back |= zip(table, table[1:] + table[:1], strict=True)
            self.assertEqual([back[i] for i in range(5)], list(order))
        self.assertEqual(counting.cycles([1, 0, 2, 4, 3]), [[0, 1], [2], [3, 4]])


class Formulas(unittest.TestCase):
    def test_the_formulas_count_the_lists(self) -> None:
        """For up to 7 items, and one more place than items."""
        for n in range(8):
            items = range(n)
            orders = sum(1 for _ in counting.permutations(items))
            self.assertEqual(orders, counting.factorial(n))
            for k in range(min(n, 5) + 2):
                cases = (
                    (counting.falling, counting.arrangements),
                    (counting.binomial, counting.combinations),
                    (counting.multichoose, counting.multisets),
                )
                for number, listing in cases:
                    with self.subTest(n=n, k=k, name=number.__name__):
                        count = sum(1 for _ in listing(items, k))
                        self.assertEqual(number(n, k), count)

    def test_against_the_math_module(self) -> None:
        """Numbers of up to 60 digits, with k above n too."""
        for n in (0, 1, 10, 57, 200):
            self.assertEqual(counting.factorial(n), math.factorial(n))
            for k in (0, 1, 2, n // 2, n, n + 3):
                self.assertEqual(counting.binomial(n, k), math.comb(n, k))
                self.assertEqual(counting.falling(n, k), math.perm(n, k))

    def test_pascal(self) -> None:
        """The triangle that is made of sums is the one of the formula, for 60 rows."""
        for n, row in enumerate(counting.pascal(60)):
            self.assertEqual(row, [counting.binomial(n, k) for k in range(n + 1)])
        self.assertEqual(counting.pascal(1), [[1]])

    def test_the_identities_of_the_note(self) -> None:
        """The sum of a row, the sum with signs, the mirror, the absorption and Vandermonde, for n up to 20."""
        c = counting.binomial
        for n in range(21):
            self.assertEqual(sum(c(n, k) for k in range(n + 1)), 2**n)
            signs = sum((-1) ** k * c(n, k) for k in range(n + 1))
            self.assertEqual(signs, int(n == 0))
            for k in range(n + 1):
                self.assertEqual(c(n, k), c(n, n - k))
                if k:
                    self.assertEqual(k * c(n, k), n * c(n - 1, k - 1))
                both = sum(c(8, i) * c(n, k - i) for i in range(k + 1))
                self.assertEqual(both, c(n + 8, k))

    def test_below_zero(self) -> None:
        for number in (counting.falling, counting.binomial, counting.multichoose):
            with self.assertRaisesRegex(ValueError, "from 0 up, not -1"):
                number(4, -1)


if __name__ == "__main__":
    unittest.main()
