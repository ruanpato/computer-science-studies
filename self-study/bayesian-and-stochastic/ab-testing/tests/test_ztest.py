"""The two-proportion z test, and how often it rejects when nothing is there to find."""

import math
import unittest

import numpy as np

from abtest import ztest
from abtest.analysis import analyse
from abtest.counts import CASES, Counts
from markov.compare import LIMIT


class ZTest(unittest.TestCase):
    def test_by_hand(self) -> None:
        """20 of 100 and 30 of 100: q = 1/4, z = 0.1 / sqrt(3/800) = 1.633."""
        one = ztest.z_test(Counts(20, 100), Counts(30, 100))
        self.assertAlmostEqual(one.z, 0.1 / math.sqrt(3 / 800), 12)
        self.assertAlmostEqual(one.p_value, 0.10247, 5)
        self.assertAlmostEqual(one.p_greater, one.p_value / 2, 12)

    def test_exchanging_the_variants_changes_the_sign(self) -> None:
        """The p-value does not care which variant is called A."""
        for case in CASES.values():
            A, B = case.counts
            one, other = ztest.z_test(A, B), ztest.z_test(B, A)
            self.assertAlmostEqual(one.z, -other.z, 12)
            self.assertAlmostEqual(one.p_value, other.p_value, 12)

    def test_nothing_to_compare(self) -> None:
        """When nobody or everybody says yes to both, z is 0 and the p-value 1."""
        for yes in (0, 10):
            one = ztest.z_test(Counts(yes, 10), Counts(yes, 10))
            self.assertEqual((one.z, one.p_value), (0.0, 1.0))

    def test_the_test_and_the_interval_may_disagree(self) -> None:
        """The bell: the interval of the difference leaves 0 outside, and the test does not reject."""
        one = analyse(*CASES["bell"].counts)
        self.assertGreater(one.confidence()[0], 0)
        self.assertEqual(one.verdicts()["z test"], "nobody")


class Size(unittest.TestCase):
    def test_equal_variants_are_rejected_about_five_times_in_a_hundred(self) -> None:
        """With 1000 people each the false-positive rate is within 0.003 of the nominal 0.05, 0.01 and 0.10."""
        for rate in (0.12, 0.3, 0.5):
            for alpha in (0.01, 0.05, 0.10):
                size = ztest.exact_size(1000, rate, alpha)
                self.assertLess(abs(size - alpha), 0.003, (rate, alpha))

    def test_the_simulation_agrees_with_the_sum(self) -> None:
        """The share of 100,000 simulated pairs is within 4.5 standard errors of the exact one, and near 0.05."""
        for seed, (size, rate) in enumerate(((20, 0.5), (200, 0.12), (1000, 0.12))):
            exact = ztest.exact_size(size, rate, 0.05)
            rng = np.random.default_rng(seed)
            share = ztest.simulated_size(size, rate, 0.05, 100_000, rng)
            error = math.sqrt(exact * (1 - exact) / 100_000)
            self.assertLessEqual(abs(share - exact), LIMIT * error)
        self.assertLess(abs(share - 0.05), 0.005)

    def test_few_yes_and_the_level_is_not_kept(self) -> None:
        """A rate of 0.02 with 20 people each: the test almost never rejects."""
        self.assertLess(ztest.exact_size(20, 0.02, 0.05), 0.001)
