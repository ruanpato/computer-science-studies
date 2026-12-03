"""Quicksort: it sorts, its comparisons have the law that the analysis gives, and no input is worse than another."""

import itertools
import math
import unittest
from fractions import Fraction
from random import Random

from randomised import exhaustive, laws, quicksort, report


def all_the_ways(items: list[int]) -> dict[int, Fraction]:
    """The probability of each number of comparisons, from every choice of the pivots."""
    return exhaustive.law(
        lambda script: quicksort.comparisons(items, quicksort.random_pivot(script))
    )


class Sorting(unittest.TestCase):
    def test_against_sorted(self) -> None:
        """3,000 random lists, many of them with repeated items, come out as the sorted() of Python leaves them."""
        rng = Random(1)
        for case in range(3000):
            items = [rng.randrange(1 + case % 40) for _ in range(rng.randrange(40))]
            pivot = quicksort.random_pivot(rng) if case % 3 else quicksort.first_pivot
            expected = sorted(items)
            quicksort.quicksort(items, pivot)
            self.assertEqual(items, expected)

    def test_a_comparison_of_ones_own(self) -> None:
        """Any function like the one of qsort works: here, the longest names first, and Z before A."""
        names = ["capivara", "tatu", "lhama", "anta", "quati", "ariranha"]
        quicksort.quicksort(
            names,
            quicksort.random_pivot(Random(2)),
            lambda a, b: len(b) - len(a) or quicksort.three_way(b, a),
        )
        expected = ["capivara", "ariranha", "quati", "lhama", "tatu", "anta"]
        self.assertEqual(names, expected)

    def test_a_partition(self) -> None:
        """n - 1 comparisons leave the smaller items, the equal ones and the larger ones, in this order."""
        rng = Random(3)
        for _ in range(2000):
            before = [rng.randrange(6) for _ in range(rng.randrange(2, 15))]
            items, compare = before[:], quicksort.Counted()
            chosen = rng.randrange(len(items))
            below, above = quicksort.partition(items, 0, len(items), chosen, compare)
            self.assertEqual(compare.calls, len(items) - 1)
            self.assertEqual(sorted(items), sorted(before))
            pivot = before[chosen]
            self.assertTrue(all(item < pivot for item in items[:below]))
            self.assertEqual(items[below:above], [pivot] * before.count(pivot))
            self.assertTrue(all(item > pivot for item in items[above:]))

    def test_the_parts_that_wait(self) -> None:
        """With the worst pivots and 2,000 items, and with random ones, at most log2(n) parts wait at a time."""
        rng = Random(4)
        for items in (list(range(2000)), [rng.random() for _ in range(2000)]):
            for pivot in (quicksort.first_pivot, quicksort.random_pivot(rng)):
                waited = quicksort.quicksort(items[:], pivot)
                self.assertLessEqual(waited, math.log2(2000))


class Comparisons(unittest.TestCase):
    def test_all_the_choices_of_the_pivots(self) -> None:
        """For up to 6 items, every way to choose the pivots gives exactly the mean, the variance and the law."""
        for n in range(7):
            law = all_the_ways(list(range(n)))
            mean = sum(count * p for count, p in law.items())
            square = sum(count**2 * p for count, p in law.items())
            self.assertEqual(mean, quicksort.expected_comparisons(n))
            self.assertEqual(square - mean**2, quicksort.comparison_variance(n))
            for count, p in enumerate(laws.quicksort_law(n)):
                self.assertAlmostEqual(p, float(law.get(count, 0)), 12)

    def test_the_input_does_not_matter(self) -> None:
        """Each of the 24 orders of 4 items has the same law of comparisons."""
        orders = [all_the_ways(list(one)) for one in itertools.permutations(range(4))]
        self.assertEqual(len(orders), 24)
        self.assertTrue(all(law == orders[0] for law in orders))

    def test_the_recurrence(self) -> None:
        """The closed form solves E(n) = n - 1 + (2 / n) (E(0) + ... + E(n - 1))."""
        means = [quicksort.expected_comparisons(n) for n in range(60)]
        for n in range(1, 60):
            self.assertEqual(means[n], n - 1 + Fraction(2, n) * sum(means[:n]))

    def test_the_pairs(self) -> None:
        """The sum of 2 / (j - i + 1) over the pairs i < j gives the same number."""
        for n in (2, 5, 30):
            pairs = itertools.combinations(range(n), 2)
            total = sum(Fraction(2, j - i + 1) for i, j in pairs)
            self.assertEqual(total, quicksort.expected_comparisons(n))

    def test_the_exact_law(self) -> None:
        """For 50 items the law adds up to 1, has the mean and the variance, and its worst case has 2^49 / 50!."""
        law = laws.quicksort_law(50)
        mean = sum(count * p for count, p in enumerate(law))
        spread = sum((count - mean) ** 2 * p for count, p in enumerate(law))
        self.assertAlmostEqual(sum(law), 1, 12)
        self.assertAlmostEqual(mean, float(quicksort.expected_comparisons(50)), 8)
        self.assertAlmostEqual(spread, float(quicksort.comparison_variance(50)), 6)
        self.assertEqual(len(law) - 1, quicksort.worst_comparisons(50))
        self.assertAlmostEqual(law[-1] * math.factorial(50) / 2**49, 1, 12)

    def test_the_measured_means(self) -> None:
        """200 sorts of 10, 100 and 1,000 items: the mean is inside the interval of one failure in a million."""
        for check in report.sort_checks((10, 100, 1000), 200, 2026):
            self.assertTrue(check.ok, check)

    def test_the_worst_case_of_the_first_item(self) -> None:
        """A sorted input and a reversed one cost n (n - 1) / 2 with the first item as the pivot."""
        for items in (list(range(300)), list(range(300))[::-1]):
            found = quicksort.comparisons(items, quicksort.first_pivot)
            self.assertEqual(found, quicksort.worst_comparisons(300))

    def test_repeated_items_cost_less(self) -> None:
        """With all the items equal, one partition is enough."""
        pivot = quicksort.random_pivot(Random(5))
        self.assertEqual(quicksort.comparisons([7] * 500, pivot), 499)

    def test_a_law_that_would_take_too_long(self) -> None:
        with self.assertRaisesRegex(ValueError, "above 100 items"):
            laws.quicksort_law(101)


if __name__ == "__main__":
    unittest.main()
