"""The master theorem next to the recurrence computed from the bottom up, and the recursion tree next to both."""

import math
import unittest
from itertools import pairwise

from algorithm_analysis.errors import AnalysisError
from algorithm_analysis.master import Recurrence, master

CASES = (
    (Recurrence(2, 2, 1), 2, "n lg n"),
    (Recurrence(1, 2, 0), 2, "lg n"),
    (Recurrence(2, 2, 0, 1), 1, "n"),
    (Recurrence(3, 2, 1), 1, "n^1.585"),
    (Recurrence(4, 2, 1), 1, "n^2"),
    (Recurrence(4, 2, 2), 2, "n^2 lg n"),
    (Recurrence(2, 2, 2), 3, "n^2"),
    (Recurrence(1, 3, 1, 1), 3, "n lg n"),
    (Recurrence(9, 3, 2), 2, "n^2 lg n"),
    (Recurrence(2, 2, 1, 1), None, "n lg^2 n"),
    (Recurrence(1, 2, 0, 1), None, "lg^2 n"),
    (Recurrence(2, 2, 1, -2), None, "n"),
)


class Master(unittest.TestCase):
    def test_cases(self) -> None:
        for recurrence, case, growth in CASES:
            answer = master(recurrence)
            self.assertEqual((answer.case, answer.growth), (case, growth), recurrence)

    def test_the_growth_is_the_one_of_the_recurrence(self) -> None:
        """T(n) over the growth changes less and less: by under 7% from 2^40 to 2^80, and by less than from 2^10 to
        2^20."""
        for recurrence, _, _ in CASES:
            growth = master(recurrence).value
            ratios = [
                recurrence.solve(depth) / growth(float(recurrence.b) ** depth)
                for depth in (10, 20, 40, 80)
            ]
            early, late = abs(ratios[1] / ratios[0] - 1), abs(ratios[3] / ratios[2] - 1)
            self.assertLess(late, 0.07, recurrence)
            self.assertLessEqual(late, early + 1e-9, recurrence)

    def test_a_wrong_growth_does_not_settle(self) -> None:
        """Without one of its two logarithms, the answer for 2 T(n/2) + n lg n keeps growing."""
        recurrence = Recurrence(2, 2, 1, 1)
        ratios = [recurrence.solve(d) / (2.0**d * d) for d in (10, 20, 40, 80)]
        for less, more in pairwise(ratios):
            self.assertGreater(more / less, 1.8)

    def test_the_sum_for_lg_lg(self) -> None:
        """2 T(n/2) + n / lg n is n (1 + H_k) for n = 2^k: a harmonic sum, and so n lg lg n."""
        recurrence = Recurrence(2, 2, 1, -1)
        self.assertEqual(master(recurrence).growth, "n lg lg n")
        for k in (1, 5, 30):
            harmonic = sum(1 / i for i in range(1, k + 1))
            self.assertAlmostEqual(recurrence.solve(k) / 2**k, 1 + harmonic)

    def test_the_levels_add_up_to_the_recurrence(self) -> None:
        for recurrence, _, _ in CASES:
            for depth in (1, 4, 9):
                total = math.fsum(recurrence.levels(depth))
                self.assertTrue(math.isclose(total, recurrence.solve(depth)))

    def test_refused(self) -> None:
        for a, b in ((0, 2), (2, 1)):
            with self.assertRaises(AnalysisError):
                Recurrence(a, b, 1)


if __name__ == "__main__":
    unittest.main()
