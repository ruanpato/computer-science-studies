"""The tolerances: the intervals against SciPy, the laws of small runs by cases, and wrong programs that are caught."""

import unittest
from fractions import Fraction
from random import Random

import numpy as np
from scipy import stats

from randomised import chance, exhaustive, quicksort, report
from randomised.laws import quicksort_law


class Intervals(unittest.TestCase):
    def test_the_interval_of_a_binomial(self) -> None:
        """Each side loses at most half of the failure, and one value less would lose more. The tails are SciPy's."""
        cases = ((1, 0.5), (20, 0.02), (500, 0.25), (20_000, 0.0003), (50_000, 0.9))
        for trials, p in cases:
            for failure in (0.05, 1e-3, 1e-6, 1e-9):
                low, high = chance.binomial_interval(trials, p, failure)
                law = stats.binom(trials, p)
                with self.subTest(trials=trials, p=p, failure=failure):
                    self.assertLessEqual(law.cdf(low - 1), failure / 2)
                    self.assertGreater(law.cdf(low), failure / 2)
                    self.assertLessEqual(law.sf(high), failure / 2)
                    self.assertGreater(law.sf(high - 1), failure / 2)

    def test_a_sure_thing_has_no_tolerance(self) -> None:
        self.assertEqual(chance.binomial_interval(50, 0.0), (0, 0))
        self.assertEqual(chance.binomial_interval(50, 1.0), (50, 50))
        with self.assertRaisesRegex(ValueError, "at least one trial"):
            chance.binomial_interval(0, 0.5)

    def test_the_interval_fails_as_often_as_it_says(self) -> None:
        """With a failure of 5%, a fair coin leaves the interval in 5% of the cases at most, and not in much less."""
        low, high = chance.binomial_interval(1000, 0.5, 0.05)
        law = stats.binom(1000, 0.5)
        outside = law.cdf(low - 1) + law.sf(high)
        self.assertTrue(0.04 < outside <= 0.05, outside)

    def test_the_mean_of_quicksort(self) -> None:
        """Chernoff's interval against the exact law of the mean of some sorts: it fails less than it says, and with the
        failure of this work it is less than a third wider than the shortest interval that keeps the promise."""
        law = quicksort_law(12)
        for runs in (1, 4, 30):
            total = np.ones(1)
            for _ in range(runs):
                total = np.convolve(total, law)
            means = np.arange(len(total)) / runs
            for failure in (0.05, 1e-3, 1e-6):
                low, high = quicksort.mean_interval(12, runs, failure)
                first, last = chance.interval(enumerate(total.tolist()), failure)
                outside = total[(means < low) | (means > high)].sum()
                with self.subTest(runs=runs, failure=failure):
                    self.assertLessEqual(outside, failure)
                    if runs > 1 and failure == chance.FAILURE:
                        self.assertLess((high - low) * runs / (last - first), 4 / 3)

    def test_two_items_have_no_luck(self) -> None:
        with self.assertRaisesRegex(ValueError, "fewer than 3 items"):
            quicksort.mean_interval(2, 10)


class Exhaustive(unittest.TestCase):
    def test_two_dice(self) -> None:
        """The law of the sum of two dice comes out of all the 36 answers."""
        law = exhaustive.law(lambda s: s.randrange(1, 7) + s.randrange(1, 7))
        self.assertEqual(law, {k: Fraction(6 - abs(k - 7), 36) for k in range(2, 13)})

    def test_questions_that_depend_on_the_answers(self) -> None:
        """A coin that decides whether a die is thrown: the branches have different lengths, and add up to 1."""

        def run(script: exhaustive.Script) -> int:
            return script.randrange(6) if script.randrange(2) else -1

        leaves = list(exhaustive.outcomes(run))
        self.assertEqual(len(leaves), 7)
        self.assertEqual(sum(p for p, _ in leaves), 1)
        self.assertEqual(exhaustive.law(run)[-1], Fraction(1, 2))

    def test_no_questions(self) -> None:
        self.assertEqual(exhaustive.law(lambda script: "same"), {"same": 1})
        with self.assertRaisesRegex(ValueError, "empty"):
            exhaustive.law(lambda script: script.randrange(0))


class WrongPrograms(unittest.TestCase):
    """The checks are of no use if a wrong program passes them too."""

    def test_a_reservoir_that_draws_from_one_place_too_few(self) -> None:
        """randrange(seen - 1) in the place of randrange(seen): late items win a little too often."""
        rng = Random(2026)
        counts = [0] * 20
        for _ in range(20_000):
            kept = list(range(5))
            for seen in range(6, 21):
                place = rng.randrange(seen - 1)
                if place < 5:
                    kept[place] = seen - 1
            for item in kept:
                counts[item] += 1
        self.assertFalse(chance.even_counts("wrong", counts, 20_000, 0.25).ok)

    def test_a_quicksort_that_prefers_small_pivots(self) -> None:
        """A pivot from the first tenth of a sorted input costs more than the analysis says."""
        rng = Random(2026)

        def pivot(low: int, high: int) -> int:
            return low + rng.randrange((high - low + 9) // 10)

        items = list(range(100))
        total = sum(quicksort.comparisons(items, pivot) for _ in range(200))
        self.assertGreater(total / 200, quicksort.mean_interval(100, 200)[1])

    def test_a_bloom_filter_without_the_mixing_step(self) -> None:
        """The plain FNV-1a hash of keys that differ in the last digits is not uniform enough."""
        checks = report.bloom_checks(1000, (2, 12, 16), 50_000, "raw")
        self.assertEqual([check.ok for check, _, _ in checks], [False] * 3)


if __name__ == "__main__":
    unittest.main()
