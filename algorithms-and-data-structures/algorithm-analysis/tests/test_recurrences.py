"""Each formula next to the recurrence that it solves, and each recurrence next to the algorithm that it counts."""

import math
import random
import unittest
from itertools import permutations
from statistics import fmean, pstdev

from algorithm_analysis import recurrences as r


def merge_sort(items: list[int]) -> tuple[list[int], int]:
    """The sorted items and the comparisons, as merge_sort() in C does it."""
    if len(items) < 2:
        return items, 0
    middle = len(items) // 2
    left, one = merge_sort(items[:middle])
    right, two = merge_sort(items[middle:])
    merged, count, i, j = [], one + two, 0, 0
    while i < len(left) and j < len(right):
        count += 1
        if right[j] < left[i]:
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    return merged + left[i:] + right[j:], count


def quick_sort(items: list[int]) -> int:
    """The comparisons with the last item as the pivot."""
    if len(items) < 2:
        return 0
    *rest, pivot = items
    small = [item for item in rest if item <= pivot]
    large = [item for item in rest if item > pivot]
    return len(rest) + quick_sort(small) + quick_sort(large)


def search(count: int, place: int) -> int:
    """The comparisons to find that a new item goes before the item `place` of `count` sorted ones."""
    low, high, comparisons = 0, count, 0
    while low < high:
        middle = low + (high - low) // 2
        comparisons += 1
        if place <= middle:
            high = middle
        else:
            low = middle + 1
    return comparisons


class AgainstTheAlgorithms(unittest.TestCase):
    def test_merge_sort_on_every_order(self) -> None:
        """Over all the orders of up to 7 items, the fewest, the most and the mean are the three recurrences."""
        for n in range(1, 8):
            counts = [merge_sort(list(order))[1] for order in permutations(range(n))]
            self.assertEqual(min(counts), r.merge_best(n))
            self.assertEqual(max(counts), r.merge_worst(n))
            self.assertAlmostEqual(fmean(counts), r.merge_average(n))

    def test_quick_sort_on_every_order(self) -> None:
        """Over all the orders of up to 7 items, the most, the mean and the deviation are the ones predicted."""
        deviations = r.quick_deviations(7)
        for n in range(1, 8):
            counts = [quick_sort(list(order)) for order in permutations(range(n))]
            self.assertEqual(max(counts), r.quick_worst(n))
            self.assertAlmostEqual(fmean(counts), r.quick_averages(n)[n])
            self.assertAlmostEqual(pstdev(counts), deviations[n])

    def test_binary_search_at_every_place(self) -> None:
        """Over all the places among up to 200 items, the fewest, the most and the mean are the recurrences."""
        for n in range(200):
            counts = [search(n, place) for place in range(n + 1)]
            self.assertEqual(min(counts), r.search_best(n))
            self.assertEqual(max(counts), r.search_worst(n))
            self.assertAlmostEqual(fmean(counts), r.search_average(n))

    def test_the_sorts_of_this_test_sort(self) -> None:
        items = random.Random(128).sample(range(1000), 300)
        self.assertEqual(merge_sort(items)[0], sorted(items))


class AgainstTheFormulas(unittest.TestCase):
    def test_worst_cases(self) -> None:
        for n in range(1, 3000):
            self.assertEqual(r.merge_worst(n), r.merge_worst_solved(n))
            self.assertEqual(r.quick_worst(n), r.quick_worst_solved(n))
            self.assertEqual(r.search_worst(n), r.search_worst_solved(n))
            self.assertEqual(r.search_best(n), r.search_best_solved(n))

    def test_powers_of_two(self) -> None:
        for k in range(1, 41):
            n = 2**k
            self.assertEqual(r.merge_worst(n), n * k - n + 1)
            self.assertEqual(r.merge_best(n), r.merge_best_solved(n))
            self.assertLess(r.merge_best(n), r.merge_average(n) + 1e-9)
            self.assertLess(r.merge_average(n), r.merge_worst(n) + 1e-9)

    def test_average_of_the_quick_sort(self) -> None:
        for n, average in enumerate(r.quick_averages(2000)):
            solved = r.quick_average_solved(n)
            self.assertTrue(math.isclose(average, solved, abs_tol=1e-8, rel_tol=1e-9))
            if n:
                self.assertLessEqual(average, 2 * n * math.log(n) + 1e-9)

    def test_deviation_of_the_quick_sort(self) -> None:
        for n, deviation in enumerate(r.quick_deviations(120)):
            self.assertAlmostEqual(deviation, r.quick_deviation_solved(n), places=5)

    def test_quarter_split_is_between_its_shortest_and_its_longest_branch(self) -> None:
        for k in range(5, 24, 3):
            n = 2**k
            total = r.quarter_split(n)
            self.assertLess(n * math.log(n, 4), total)
            self.assertLess(total, n * math.log(n, 4 / 3) + n)


if __name__ == "__main__":
    unittest.main()
