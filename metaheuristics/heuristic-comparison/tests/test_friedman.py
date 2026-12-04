"""Friedman's test, the chi-square tail, the critical difference and the correction of Holm."""

import itertools
import math
import random
import unittest
from fractions import Fraction

import numpy as np
from scipy import stats

from comparison.correction import holm
from comparison.friedman import (
    chi_square_tail,
    critical_difference,
    friedman,
    range_probability,
)

# The table of the example of the concept note: four instances and three techniques.
BY_HAND = ((10, 12, 15), (20, 21, 29), (33, 31, 40), (41, 44, 50))


class Tails(unittest.TestCase):
    def test_against_scipy(self) -> None:
        """For 1 to 12 degrees of freedom and values up to 200, the tail is that of SciPy to 12 digits."""
        for freedom, value in itertools.product(
            range(1, 13), (0.01, 0.5, 1, 3, 10, 40, 200)
        ):
            other = stats.chi2.sf(value, freedom)
            found = chi_square_tail(value, freedom)
            self.assertTrue(math.isclose(found, other, rel_tol=1e-12), (freedom, value))

    def test_the_end_cases(self) -> None:
        """Everything is at least 0, and no freedom is refused."""
        self.assertEqual(chi_square_tail(0, 3), 1)
        with self.assertRaisesRegex(ValueError, "0 degrees"):
            chi_square_tail(1, 0)

    def test_the_range_of_normal_numbers(self) -> None:
        """The probabilities and the critical differences are those of SciPy's studentized range."""
        for count, size in itertools.product((2, 3, 8, 20), (0.5, 2, 3.5, 6)):
            other = stats.studentized_range.cdf(size, count, np.inf)
            self.assertAlmostEqual(range_probability(size, count), other, places=8)
        for count, blocks in ((3, 4), (8, 24)):
            size = stats.studentized_range.ppf(0.95, count, np.inf) / math.sqrt(2)
            other = size * math.sqrt(count * (count + 1) / (6 * blocks))
            self.assertAlmostEqual(critical_difference(count, blocks), other, places=6)
        with self.assertRaisesRegex(ValueError, "2 columns"):
            critical_difference(1, 5)


class Friedman(unittest.TestCase):
    def test_the_example_by_hand(self) -> None:
        """The mean ranks are 1.25, 1.75 and 3, and the statistic is 6.5."""
        found = friedman(BY_HAND)
        self.assertEqual(found.ranks, (1.25, 1.75, 3))
        self.assertAlmostEqual(found.statistic, 6.5)
        self.assertAlmostEqual(found.p, math.exp(-3.25))
        self.assertAlmostEqual(found.agreement, 6.5 / 8)

    def test_against_scipy(self) -> None:
        """For 200 tables of 3 to 9 columns, most of them with ties, the statistic and the p-value are SciPy's."""
        rng = np.random.default_rng(1)
        for _ in range(200):
            size = rng.integers(2, 25), rng.integers(3, 10)
            table = rng.integers(0, rng.integers(3, 40), size)
            if (table == table[:, :1]).all():
                continue
            other = stats.friedmanchisquare(*table.T)
            found = friedman(table.tolist())
            self.assertAlmostEqual(found.statistic, other.statistic, places=9)
            self.assertAlmostEqual(found.p, other.pvalue, places=12)

    def test_it_does_not_depend_on_the_scale_of_a_row(self) -> None:
        """Another unit for each instance changes nothing, because only the order in a row counts."""
        rng = random.Random(2)
        table = [[rng.random() for _ in range(5)] for _ in range(8)]
        scaled = [
            [math.exp(3 * value) * 10**i for value in row]
            for i, row in enumerate(table)
        ]
        self.assertEqual(friedman(table), friedman(scaled))

    def test_rows_that_say_nothing_or_the_same(self) -> None:
        """When every technique ties everywhere the p-value is 1, and when all rows agree W is 1."""
        self.assertEqual(friedman([[4, 4, 4]] * 5).p, 1)
        self.assertEqual(friedman([[4, 4, 4]] * 5).agreement, 0)
        self.assertAlmostEqual(friedman([[1, 2, 3, 4]] * 5).agreement, 1)

    def test_tables_that_are_too_small_are_refused(self) -> None:
        """One row, two columns and rows of different lengths have no test here."""
        for table in ([], [[1, 2, 3]], [[1, 2], [2, 1]]):
            with self.assertRaisesRegex(ValueError, "at least 2 rows and 3 columns"):
                friedman(table)
        with self.assertRaisesRegex(ValueError, "same number of columns"):
            friedman([[1, 2, 3], [1, 2]])

    def test_the_approximation_against_every_order(self) -> None:
        """For 6 rows of 3 techniques, all the 6^5 orders say how far the chi-square is from the truth: 0.04 at most."""
        orders = list(itertools.permutations((1, 2, 3)))
        found: dict[float, int] = {}
        for rows in itertools.product(orders, repeat=5):
            sums = [sum(column) for column in zip((1, 2, 3), *rows, strict=True)]
            value = 12 / (6 * 3 * 4) * sum(s * s for s in sums) - 3 * 6 * 4
            found[round(value, 9)] = found.get(round(value, 9), 0) + 1
        for value in found:
            exact = sum(n for other, n in found.items() if other >= value) / 6**5
            if exact <= 0.1:
                self.assertLess(abs(exact - chi_square_tail(value, 2)), 0.04)

    def test_the_approximation_for_the_size_of_the_experiment(self) -> None:
        """24 rows of 8 equal techniques are called different in about 4.7% of the tables, less than the level of 5%.

        The 4.7% come from 1,200,000 other tables, and a right program leaves the interval with probability 1e-6.
        """
        rng = np.random.default_rng(3)
        ranks = rng.random((20_000, 24, 8)).argsort(axis=2) + 1
        means = ranks.mean(axis=1)
        values = 12 * 24 / (8 * 9) * ((means - 4.5) ** 2).sum(axis=1)
        called = (values >= stats.chi2.isf(0.05, 7)).sum()
        low, high = stats.binom.interval(1 - 1e-6, 20_000, 0.0469)
        self.assertTrue(low <= called <= high, called)
        one = friedman(ranks[0].tolist())
        self.assertAlmostEqual(one.statistic, values[0])


class Holm(unittest.TestCase):
    def test_the_example_by_hand(self) -> None:
        """Of 0.01, 0.04, 0.03 and 0.005, the adjusted ones are 0.03, 0.06, 0.06 and 0.02."""
        given = [Fraction(p) for p in ("0.01", "0.04", "0.03", "0.005")]
        wanted = [Fraction(p) for p in ("0.03", "0.06", "0.06", "0.02")]
        self.assertEqual(holm(given), wanted)

    def test_against_the_closed_testing_that_defines_it(self) -> None:
        """An adjusted p-value is the largest, over the groups that have it, of the smallest times the group's size."""
        rng = random.Random(4)
        for _ in range(60):
            given = [
                Fraction(rng.randint(0, 30), 100) for _ in range(rng.randint(1, 7))
            ]
            found = holm(given)
            for place, adjusted in enumerate(found):
                others = [p for i, p in enumerate(given) if i != place]
                worst = max(
                    min(1, (size + 1) * min([given[place], *group]))
                    for size in range(len(others) + 1)
                    for group in itertools.combinations(others, size)
                )
                self.assertEqual(adjusted, worst)

    def test_the_end_cases(self) -> None:
        """One p-value stays as it is, none is above 1, and an empty family is empty."""
        self.assertEqual(holm([0.3]), [0.3])
        self.assertEqual(holm([0.9, 0.8]), [1, 1])
        self.assertEqual(holm([]), [])


if __name__ == "__main__":
    unittest.main()
