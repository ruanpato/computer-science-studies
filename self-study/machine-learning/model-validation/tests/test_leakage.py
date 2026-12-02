"""What leaks, what does not, and the intervals and searches that go beyond one score."""

import unittest

import numpy as np

from validation import budget
from validation.data import omens
from validation.intervals import bootstrap_interval, coverage, folds_interval
from validation.leakage import selection_leak, winners_flattery


class Leakage(unittest.TestCase):
    def test_omens_chosen_outside_the_folds_predict_a_coin(self) -> None:
        """Twenty contests with nothing to learn: the leaking protocol claims over 85%, the pipeline and new
        bakers say 50%."""
        leak = selection_leak()
        self.assertGreater(leak.outside.mean(), 0.85)
        self.assertGreater(leak.outside.min(), leak.new.max())
        self.assertLess(abs(leak.inside.mean() - 0.5), 0.05)
        self.assertLess(abs(leak.new.mean() - 0.5), 0.02)

    def test_the_winner_of_fifty_useless_models_looks_good(self) -> None:
        """The best of 50 models worth 50% scores over 60% in every contest; nested cross-validation does not
        believe it."""
        flattery = winners_flattery(contests=10)
        self.assertGreater(flattery.best.min(), 0.6)
        self.assertLess(abs(flattery.nested.mean() - 0.5), 0.08)

    def test_half_of_the_bakers_win(self) -> None:
        """The ribbons are balanced, so the majority class is worth 50% too, and an odd contest is refused."""
        self.assertEqual(np.bincount(omens(40, 3, 1).y).tolist(), [20, 20])
        with self.assertRaisesRegex(ValueError, "even"):
            omens(41)


class Intervals(unittest.TestCase):
    def test_the_bootstrap_of_a_share_is_close_to_the_normal_interval(self) -> None:
        """For 400 results, 320 of them right, the ends are 0.8 -+ 1.96 sqrt(0.8 * 0.2 / 400) to 0.005."""
        low, high = bootstrap_interval(np.repeat([1, 0], [320, 80]), resamples=20_000)
        self.assertAlmostEqual(low, 0.8 - 1.96 * 0.02, delta=0.005)
        self.assertAlmostEqual(high, 0.8 + 1.96 * 0.02, delta=0.005)

    def test_results_without_spread_give_a_point(self) -> None:
        """All right: every resample is all right, so the interval is 1 to 1, which is too sure of itself."""
        self.assertEqual(bootstrap_interval(np.ones(30)), (1.0, 1.0))

    def test_the_interval_of_the_folds_by_hand(self) -> None:
        """Scores 0.7 0.8 0.8 0.8 0.9: mean 0.8, deviation sqrt(0.005), half width 2.776 sqrt(0.005 / 5)."""
        low, high = folds_interval(np.array([0.7, 0.8, 0.8, 0.8, 0.9]))
        self.assertAlmostEqual(high - low, 2 * 2.776445 * np.sqrt(0.001))
        self.assertAlmostEqual((high + low) / 2, 0.8)
        with self.assertRaisesRegex(ValueError, "5 and 10 folds"):
            folds_interval(np.zeros(7))

    def test_the_intervals_hold_the_truth_most_of_the_time(self) -> None:
        """Over 100 invented batches of loaves, both intervals hold the true accuracy in 85% or more."""
        result = coverage(simulations=100, new_loaves=20_000)
        self.assertGreaterEqual(result.covered(result.bootstrap), 0.85)
        self.assertGreaterEqual(result.covered(result.folds), 0.85)
        self.assertLess(abs((result.estimate - result.truth).mean()), 0.01)


class Budget(unittest.TestCase):
    def test_the_grid_and_the_draws_stay_in_the_ranges(self) -> None:
        """A 3 by 3 grid holds degrees 3, 8 and 13 and three penalties; 500 draws hold every degree."""
        grid = budget.grid_settings(3)
        self.assertEqual(len(set(grid)), 9)
        self.assertEqual(sorted({degree for degree, _ in grid}), [3, 8, 13])
        draws = budget.random_settings(500, 1)
        self.assertEqual({degree for degree, _ in draws}, set(range(1, 16)))
        self.assertTrue(all(1e-6 <= alpha <= 1e2 for _, alpha in draws))

    def test_a_larger_budget_lowers_the_risk_of_the_choice(self) -> None:
        """Over 40 datasets, 25 settings end with a lower mean risk than 4, for both searches, and no setting
        goes below the noise."""
        small, large = budget.compare(sides=(2, 5))
        self.assertEqual((small.budget, large.budget), (4, 25))
        self.assertLess(large.grid.mean(), small.grid.mean())
        self.assertLess(large.random.mean(), small.random.mean())
        self.assertGreater(min(large.grid.min(), large.random.min()), 9.0)


if __name__ == "__main__":
    unittest.main()
