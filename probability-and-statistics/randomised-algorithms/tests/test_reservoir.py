"""Reservoir sampling: every item and every group with the same chance, from a stream that is read once."""

import math
import unittest
from collections.abc import Iterator
from fractions import Fraction
from random import Random

from randomised import exhaustive, report, reservoir


class AllTheCases(unittest.TestCase):
    def test_every_group_has_the_same_probability(self) -> None:
        """For seven sizes of the stream and of the sample, all the outcomes of algorithm R were counted: each group of k
        of the n items has probability 1 / C(n, k), exactly."""
        for items, size in ((1, 1), (4, 1), (5, 2), (6, 3), (7, 2), (7, 6), (8, 4)):
            law = exhaustive.law(
                lambda s, n=items, k=size: frozenset(
                    reservoir.algorithm_r(range(n), k, s).items
                )
            )
            groups = math.comb(items, size)
            self.assertEqual(len(law), groups)
            self.assertEqual(set(law.values()), {Fraction(1, groups)})

    def test_the_places_are_not_shuffled(self) -> None:
        """The group is uniform and its order is not: the first item is never in the second place."""
        law = exhaustive.law(
            lambda s: tuple(reservoir.algorithm_r(range(4), 2, s).items)
        )
        self.assertFalse(any(sample[1] == 0 for sample in law))

    def test_the_changes(self) -> None:
        """The mean number of items that enter after the first k, over all the outcomes."""
        for items, size in ((5, 2), (7, 3)):
            law = exhaustive.law(
                lambda s, n=items, k=size: reservoir.algorithm_r(range(n), k, s).changes
            )
            mean = float(sum(changes * p for changes, p in law.items()))
            self.assertAlmostEqual(mean, reservoir.expected_changes(items, size), 12)


class Streams(unittest.TestCase):
    def test_both_algorithms_are_fair(self) -> None:
        """20,000 samples of 5 of 20 items, and of 3 of 6: the count that is farthest from the mean is inside."""
        for check in report.reservoir_checks(20, 5, 20_000, 2026):
            self.assertTrue(check.ok, check)

    def test_a_sample_of_one(self) -> None:
        """The smallest reservoir, with both algorithms."""
        for check in report.reservoir_checks(7, 1, 20_000, 2026):
            self.assertTrue(check.ok, check)

    def test_a_stream_is_read_once(self) -> None:
        """A generator that cannot start again is enough, and it is read to the end."""

        def queue(read: list[int]) -> Iterator[int]:
            for k in range(1000):
                read.append(k)
                yield k

        for sample in reservoir.ALGORITHMS.values():
            read: list[int] = []
            kept = sample(queue(read), 10, Random(13)).items
            self.assertEqual(read, list(range(1000)))
            self.assertEqual(len(set(kept)), 10)

    def test_short_streams(self) -> None:
        """With fewer items than places, all of them are the sample."""
        for sample in reservoir.ALGORITHMS.values():
            self.assertEqual(sample([], 3, Random(1)).items, [])
            self.assertEqual(sample("ab", 3, Random(1)).items, ["a", "b"])
            self.assertEqual(sample("abc", 3, Random(1)).items, ["a", "b", "c"])
            with self.assertRaisesRegex(ValueError, "at least one item"):
                sample("abc", 0)

    def test_without_a_seed(self) -> None:
        for sample in reservoir.ALGORITHMS.values():
            self.assertEqual(len(set(sample(range(100), 8).items)), 8)

    def test_the_random_numbers(self) -> None:
        """R asks for one for each item after the first k. L asks for three for each change, and two to find the end."""
        slow = reservoir.algorithm_r(range(100_000), 5, Random(14))
        self.assertEqual(slow.draws, 100_000 - 5)
        fast = reservoir.algorithm_l(range(100_000), 5, Random(14))
        self.assertEqual(fast.draws, 3 * fast.changes + 2)
        self.assertLess(fast.draws, 400)

    def test_a_logarithm_near_both_ends(self) -> None:
        """ln(1 - e^x) keeps its digits when e^x is almost 1 and when it is almost 0."""
        self.assertAlmostEqual(reservoir.log1mexp(-1e-12) / math.log(1e-12), 1, 12)
        self.assertAlmostEqual(reservoir.log1mexp(-50) / -math.exp(-50), 1, 12)
        self.assertAlmostEqual(reservoir.log1mexp(-1), math.log(1 - math.exp(-1)), 14)
        self.assertEqual(reservoir.log1mexp(0.0), -math.inf)
        self.assertEqual(reservoir.log1mexp(-1000), 0)


if __name__ == "__main__":
    unittest.main()
