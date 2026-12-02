"""The gambler's ruin by formula, as an absorbing chain and game by game; absorbing chains in general."""

import math
import unittest

import numpy as np

from markov.absorbing import absorption, simulate
from markov.chain import Chain, load_chain
from markov.compare import Comparison, mean, proportion
from markov.ruin import expected_bets, play, ruin_chain, ruin_probability


class Formulas(unittest.TestCase):
    def test_the_formulas_solve_the_equations_of_one_bet(self) -> None:
        """A bet later the gambler is in the same game with one coin more or less: h(i) = p h(i+1) + q h(i-1), and
        the bets are one more than the average of both neighbours."""
        for p in (0.1, 0.45, 0.4999, 0.5, 0.5001, 0.6, 0.95):
            for goal in (2, 7, 50):
                h = [ruin_probability(p, i, goal) for i in range(goal + 1)]
                t = [expected_bets(p, i, goal) for i in range(goal + 1)]
                self.assertEqual((h[0], h[goal]), (1.0, 0.0))
                for i in range(1, goal):
                    self.assertAlmostEqual(h[i], p * h[i + 1] + (1 - p) * h[i - 1])
                    later = p * t[i + 1] + (1 - p) * t[i - 1]
                    self.assertAlmostEqual(t[i], 1 + later, places=6)

    def test_the_formulas_are_the_fundamental_matrix(self) -> None:
        for p in (0.3, 0.47, 0.5, 0.55):
            for goal in (2, 5, 20):
                game = absorption(ruin_chain(p, goal))
                for row, start in enumerate(game.transient):
                    ruined = ruin_probability(p, start, goal)
                    self.assertAlmostEqual(game.ends[row, 0], ruined, places=10)
                    bets = expected_bets(p, start, goal)
                    self.assertAlmostEqual(game.steps[row], bets, places=7)

    def test_extreme_games(self) -> None:
        """Sure bets, purses where the powers of r do not fit in a double, and a game that is fair but for rounding."""
        self.assertEqual(ruin_probability(1.0, 1, 10), 0.0)
        self.assertEqual(ruin_probability(0.0, 9, 10), 1.0)
        self.assertEqual(expected_bets(0.0, 9, 10), 9.0)
        self.assertEqual(expected_bets(1.0, 9, 10), 1.0)
        self.assertEqual(ruin_probability(0.1, 5000, 10_000), 1.0)
        self.assertAlmostEqual(ruin_probability(0.1, 9999, 10_000), 8 / 9)
        self.assertAlmostEqual(ruin_probability(0.5 + 1e-13, 3, 10), 0.7, places=10)
        self.assertEqual(ruin_probability(0.5, 0, 10), 1.0)
        self.assertEqual(expected_bets(0.3, 10, 10), 0.0)

    def test_wrong_games_are_refused(self) -> None:
        for p, start, goal, message in (
            (1.5, 1, 10, "between 0 and 1"),
            (0.5, 11, 10, "between 0 and 10 coins"),
            (0.5, 0, 1, "at least 2 coins"),
        ):
            with self.assertRaisesRegex(ValueError, message):
                ruin_probability(p, start, goal)


class Games(unittest.TestCase):
    def test_ruin_and_duration_agree_with_the_formulas(self) -> None:
        """20,000 games of each kind with a fixed seed, within 4.5 standard errors; the variance of the number of
        bets comes from the fundamental matrix."""
        rng = np.random.default_rng(2026)
        for p, start, goal in ((0.5, 3, 10), (0.47, 8, 20), (0.6, 2, 15), (0.3, 4, 5)):
            game = absorption(ruin_chain(p, goal))
            variance = float(game.variance[game.transient.index(start)])
            ruined, bets = play(p, start, goal, 20_000, rng)
            exact = ruin_probability(p, start, goal)
            self.assertTrue(proportion("ruin", exact, ruined).agrees)
            expected = expected_bets(p, start, goal)
            self.assertTrue(mean("bets", expected, bets, variance).agrees)

    def test_the_parity_of_the_bets(self) -> None:
        """From 3 coins to 0 takes an odd number of bets, at least 3; from 3 to 10, an odd number, at least 7."""
        ruined, bets = play(0.5, 3, 10, 5000, np.random.default_rng(1))
        self.assertTrue((bets % 2 == 1).all())
        self.assertGreaterEqual(bets[ruined].min(), 3)
        self.assertGreaterEqual(bets[~ruined].min(), 7)

    def test_a_game_that_is_over_takes_no_bets(self) -> None:
        ruined, bets = play(0.5, 10, 10, 5, np.random.default_rng(1))
        self.assertFalse(ruined.any())
        self.assertEqual(bets.sum(), 0)


class Absorption(unittest.TestCase):
    def test_one_trial_after_the_other_is_geometric(self) -> None:
        """Success with probability p: 1/p steps on average, with variance (1 - p) / p^2."""
        p = 0.2
        found = absorption(Chain(("trying", "done"), [[1 - p, p], [0, 1]]))
        self.assertAlmostEqual(found.steps[0], 1 / p)
        self.assertAlmostEqual(found.variance[0], (1 - p) / p**2)

    def test_the_visits_are_the_sum_of_the_powers(self) -> None:
        chain = load_chain("paperwork")
        found = absorption(chain)
        q = chain.transition[:4, :4]
        total = sum(np.linalg.matrix_power(q, k) for k in range(400))
        np.testing.assert_allclose(found.visits, total)
        np.testing.assert_allclose(found.ends.sum(axis=1), 1.0)

    def test_trips_agree_with_the_fundamental_matrix(self) -> None:
        """20,000 forms from each desk of the town hall, with a fixed seed."""
        chain = load_chain("paperwork")
        found = absorption(chain)
        rng = np.random.default_rng(2026)
        for row, start in enumerate(found.transient):
            last, steps = simulate(chain, start, 20_000, rng)
            for column, end in enumerate(found.absorbing):
                exact = float(found.ends[row, column])
                self.assertTrue(proportion("end", exact, last == end).agrees)
            exact, variance = float(found.steps[row]), float(found.variance[row])
            self.assertTrue(mean("steps", exact, steps, variance).agrees)

    def test_chains_that_never_end_are_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least one state that it never"):
            absorption(load_chain("cat"))
        table = [[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0.5, 0.5], [0, 0, 0, 1]]
        with self.assertRaisesRegex(ValueError, "never ends from a, b"):
            absorption(Chain(("a", "b", "c", "d"), table))


class Tolerance(unittest.TestCase):
    def test_the_tolerance_catches_a_wrong_value(self) -> None:
        """20,000 fair games held against the formula of a game with p = 0.49 are more than ten errors away."""
        ruined, _ = play(0.5, 3, 10, 20_000, np.random.default_rng(1))
        wrong = proportion("ruin", ruin_probability(0.49, 3, 10), ruined)
        self.assertFalse(wrong.agrees)
        self.assertGreater(wrong.distance, 10)

    def test_without_chance_the_values_must_be_equal(self) -> None:
        self.assertTrue(Comparison("", 1.0, 1.0, 0.0).agrees)
        self.assertEqual(Comparison("", 1.0, 1.1, 0.0).distance, math.inf)


if __name__ == "__main__":
    unittest.main()
