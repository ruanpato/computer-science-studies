"""The coverage of the intervals: exact sums, and a simulation that a seed makes reproducible."""

import unittest

from beta_binomial.coverage import (
    METHODS,
    coverage_curve,
    exact_coverage,
    intervals_of,
    standard_error,
)
from beta_binomial.intervals import clopper_pearson

PS = [0.05, 0.13, 0.3, 0.5, 0.71, 0.92]


class Coverage(unittest.TestCase):
    def test_clopper_pearson_never_covers_less_than_its_level(self) -> None:
        for trials in (5, 10, 20):
            table = intervals_of(clopper_pearson, trials, 0.95)
            for i in range(1, 100):
                self.assertGreaterEqual(
                    exact_coverage(table, i / 100), 0.95, msg=f"n={trials} p={i / 100}"
                )

    def test_wald_covers_far_less_than_its_level_near_the_ends(self) -> None:
        rows = coverage_curve(10, [0.05, 0.1], draws=10, seed=1)
        for row in rows:
            self.assertLess(row.exact["Wald"], 0.7)

    def test_the_same_seed_gives_the_same_simulation(self) -> None:
        first = coverage_curve(10, PS, draws=500, seed=2026)
        again = coverage_curve(10, PS, draws=500, seed=2026)
        other = coverage_curve(10, PS, draws=500, seed=2027)
        self.assertEqual(first, again)
        self.assertNotEqual(first, other)

    def test_the_simulation_agrees_with_the_exact_coverage_within_its_error(
        self,
    ) -> None:
        draws = 4000
        for row in coverage_curve(12, PS, draws=draws, seed=2026):
            for name in METHODS:
                error = max(standard_error(row.exact[name], draws), 1 / draws)
                self.assertLessEqual(
                    abs(row.simulated[name] - row.exact[name]),
                    4.5 * error,
                    msg=f"{name} p={row.p}",
                )


if __name__ == "__main__":
    unittest.main()
