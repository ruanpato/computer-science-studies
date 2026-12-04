"""Wilcoxon's test: an example by hand, every way to give signs, and SciPy."""

import itertools
import math
import random
import unittest
from fractions import Fraction

import numpy as np
from scipy import stats

from comparison.wilcoxon import (
    distribution,
    exact_p,
    midranks,
    normal_p,
    shift,
    signed_ranks,
    walsh_averages,
)

# The differences of the example of the concept note.
BY_HAND = (-4, -1, 3, -6, -2, -5)


def cases(count: int, largest: int, seed: int):
    """Random differences of small whole numbers, so that many are equal and some are zero."""
    rng = random.Random(seed)
    for _ in range(count):
        size = rng.randint(1, largest)
        yield [rng.randint(-4, 5) for _ in range(size)]


class Ranks(unittest.TestCase):
    def test_equal_values_share_their_ranks(self) -> None:
        """The second and the third of four are equal, and both get 2.5."""
        self.assertEqual(midranks([7, 1, 7, 9]), [2.5, 1, 2.5, 4])
        self.assertEqual(midranks([5, 5, 5]), [2, 2, 2])
        self.assertEqual(midranks([]), [])

    def test_against_scipy(self) -> None:
        """The ranks of 200 lists with repeated values are those of scipy.stats.rankdata."""
        for values in cases(200, 30, seed=1):
            self.assertEqual(midranks(values), list(stats.rankdata(values)))

    def test_the_two_rules_for_a_zero(self) -> None:
        """With Pratt's rule the zero keeps the rank 1 from the others; with Wilcoxon's it is not there."""
        values = [0, 2, -3, 5]
        self.assertEqual(signed_ranks(values, "pratt").ranks, (0, 2, 3, 4))
        self.assertEqual(signed_ranks(values, "drop").ranks, (0, 1, 2, 3))
        for rule in ("pratt", "drop"):
            self.assertEqual(signed_ranks(values, rule).zeros, 1)
        with self.assertRaisesRegex(ValueError, "pratt or drop"):
            signed_ranks(values, "split")

    def test_numbers_that_are_not_finite_are_refused(self) -> None:
        """An infinite difference has no rank that means anything."""
        for wrong in (math.inf, math.nan):
            with self.assertRaisesRegex(ValueError, "finite"):
                signed_ranks([1, wrong])


class Exact(unittest.TestCase):
    def test_the_example_by_hand(self) -> None:
        """Six pairs with one against the rest: the sums are 3 and 18, and 10 of the 64 ways are as far apart."""
        found = signed_ranks(BY_HAND)
        self.assertEqual((found.plus, found.minus), (3, 18))
        self.assertEqual(exact_p(found), Fraction(10, 64))
        self.assertAlmostEqual(found.effect, -15 / 21)

    def test_against_every_way_to_give_signs(self) -> None:
        """For 150 lists of up to 11 differences, with ties and zeros, the p-value is the one of the whole list."""
        for rule in ("pratt", "drop"):
            for values in cases(150, 11, seed=2):
                found = signed_ranks(values, rule)
                ranks = [rank for rank in found.ranks if rank]
                total = sum(ranks)
                seen = abs(found.plus - found.minus)
                as_far = 0
                for signs in itertools.product((0, 1), repeat=len(ranks)):
                    plus = sum(itertools.compress(ranks, signs))
                    as_far += abs(2 * plus - total) >= seen
                self.assertEqual(exact_p(found), Fraction(as_far, 2 ** len(ranks)))

    def test_the_distribution_is_symmetric_and_complete(self) -> None:
        """The counts of 24 ranks add up to 2^24 and read the same from both ends."""
        counts = distribution(range(1, 25))
        self.assertEqual(sum(counts), 2**24)
        self.assertEqual(counts, counts[::-1])
        self.assertEqual(len(counts), 2 * 300 + 1)

    def test_against_scipy_without_ties(self) -> None:
        """For 200 samples of 1 to 50 different numbers, scipy.stats.wilcoxon has the same exact p-value."""
        rng = np.random.default_rng(3)
        for _ in range(200):
            values = rng.normal(0.3, 1, rng.integers(1, 51))
            other = stats.wilcoxon(values, method="exact")
            found = signed_ranks(values.tolist())
            self.assertEqual(min(found.plus, found.minus), other.statistic)
            self.assertTrue(
                math.isclose(float(exact_p(found)), other.pvalue, rel_tol=1e-12)
            )

    def test_against_scipy_with_ties_and_zeros(self) -> None:
        """With both rules, the permutation test of SciPy gives the same p-value for 60 lists of small numbers."""
        for rule, name in (("pratt", "pratt"), ("drop", "wilcox")):
            for values in cases(30, 9, seed=4):
                if len(values) < 2 or not any(values):
                    continue
                other = stats.wilcoxon(
                    values,
                    zero_method=name,
                    method=stats.PermutationMethod(n_resamples=10**6),
                )
                found = float(exact_p(signed_ranks(values, rule)))
                self.assertAlmostEqual(found, other.pvalue, places=12, msg=f"{values}")

    def test_the_end_cases(self) -> None:
        """No differences, only zeros and one difference say nothing: the p-value is 1."""
        for values in ([], [0, 0, 0], [3]):
            found = signed_ranks(values)
            self.assertEqual(exact_p(found), 1)
        self.assertEqual(signed_ranks([0, 0]).effect, 0)
        self.assertEqual(normal_p(signed_ranks([0, 0])), 1)

    def test_six_pairs_is_the_least_for_five_per_cent(self) -> None:
        """When one technique wins everywhere, n pairs give 2 / 2^n: 0.0625 for 5 and 0.03125 for 6."""
        for size in range(1, 30):
            found = exact_p(signed_ranks(range(1, size + 1)))
            self.assertEqual(found, Fraction(2, 2**size))


class Normal(unittest.TestCase):
    def test_against_scipy(self) -> None:
        """The normal approximation is that of SciPy for 300 lists, both rules, with the correction and without."""
        names = {"pratt": "pratt", "drop": "wilcox"}
        for rule, continuity in itertools.product(names, (False, True)):
            for values in cases(75, 40, seed=5):
                found = signed_ranks(values, rule)
                if not any(values) or continuity and found.plus == found.minus:
                    continue  # SciPy returns nan for the first, and goes past the middle for the second
                other = stats.wilcoxon(
                    values,
                    zero_method=names[rule],
                    correction=continuity,
                    method="asymptotic",
                )
                self.assertAlmostEqual(
                    normal_p(found, continuity), other.pvalue, places=12
                )

    def test_it_comes_close_to_the_exact_one(self) -> None:
        """For 24 pairs the two are within 0.01 of each other wherever the sums may be."""
        counts = distribution(range(1, 25))
        total = 300
        for plus in range(total + 1):
            exact = min(1, 2 * sum(counts[: 2 * min(plus, total - plus) + 1]) / 2**24)
            # The ranks 1 to 24 with the sum on the positive side, chosen from the largest down.
            left, signs = plus, []
            for rank in range(24, 0, -1):
                signs.append(rank if rank <= left else -rank)
                left -= rank if rank <= left else 0
            found = signed_ranks(signs)
            self.assertEqual(found.plus, plus)
            self.assertLess(abs(normal_p(found, continuity=True) - exact), 0.01)


class Shifts(unittest.TestCase):
    def test_the_example_by_hand(self) -> None:
        """The 21 averages of the example have the middle one at -3."""
        self.assertEqual(len(walsh_averages(BY_HAND)), 21)
        self.assertEqual(shift(BY_HAND).estimate, -3)

    def test_the_interval_is_what_the_test_does_not_reject(self) -> None:
        """Inside the interval the test keeps the shift, and outside it rejects it, for 60 samples and 2 levels."""
        rng = np.random.default_rng(6)
        for level, _ in itertools.product((0.95, 0.8), range(30)):
            values = rng.normal(1, 2, rng.integers(6, 16)).tolist()
            ends = shift(values, level).interval
            assert ends
            for end, inside in zip(ends, (1e-9, -1e-9), strict=True):
                for step, kept in ((inside, True), (-inside, False)):
                    moved = [value - end - step for value in values]
                    p = exact_p(signed_ranks(moved))
                    self.assertEqual(p > 1 - Fraction(str(level)), kept)

    def test_too_few_pairs_have_no_interval(self) -> None:
        """Five pairs cannot reach 95%, so there is no interval, and six have the whole range of the differences."""
        self.assertIsNone(shift([1, 2, 3, 4, 5]).interval)
        self.assertEqual(shift([1, 2, 3, 4, 5, 6]).interval, (1, 6))

    def test_wrong_arguments(self) -> None:
        """No differences and a level of 95 are refused."""
        with self.assertRaisesRegex(ValueError, "no differences"):
            shift([])
        with self.assertRaisesRegex(ValueError, "between 0 and 1"):
            shift([1], 95)


if __name__ == "__main__":
    unittest.main()
