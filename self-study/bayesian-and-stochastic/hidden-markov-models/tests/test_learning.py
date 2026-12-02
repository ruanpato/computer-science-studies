"""Baum-Welch: it never goes down, it finds a known model again, and it stops where it should."""

import unittest

import numpy as np

from hmm.brute_force import enumerate_paths
from hmm.inference import log_likelihood
from hmm.learning import aligned, baum_welch, best_of_restarts, expected_counts
from hmm.model import Model, load_model, random_model


class NeverDown(unittest.TestCase):
    def test_the_log_likelihood_never_decreases(self) -> None:
        """40 random starts on random data, one or several sequences: no iteration loses more than rounding."""
        rng = np.random.default_rng(116)
        for _ in range(40):
            n, m = rng.integers(1, 5), rng.integers(2, 6)
            sequences = [
                rng.integers(0, m, rng.integers(1, 40))
                for _ in range(rng.integers(1, 5))
            ]
            start = random_model(range(n), range(m), rng)
            history = baum_welch(start, sequences, 60, -np.inf).history
            self.assertEqual(len(history), 61)
            self.assertGreaterEqual(np.diff(history).min(), -1e-9 * abs(history[0]))

    def test_the_rows_stay_distributions_and_the_zeros_stay_zero(self) -> None:
        """The coffee machine never learns to skip a stage, because its zeros have expected count zero."""
        coffee = load_model("coffee")
        _, noises = coffee.sample(400, np.random.default_rng(1))
        learned = baum_welch(coffee, [noises], 30, 0.0).model
        np.testing.assert_array_equal(learned.transition[coffee.transition == 0], 0)
        np.testing.assert_allclose(learned.emission.sum(axis=1), 1)


class Counts(unittest.TestCase):
    def test_the_expected_counts_are_those_of_the_enumeration(self) -> None:
        """Two short sequences: starts, transitions and emissions add up over every path of each one."""
        model = load_model("coffee")
        sequences = [np.array([0, 0, 2, 2]), np.array([1, 0, 2])]
        starts, moves, emissions, _ = expected_counts(model, sequences)
        expected = [np.zeros(3), np.zeros((3, 3)), np.zeros((3, 3))]
        for observations in sequences:
            every = enumerate_paths(
                model.initial, model.transition, model.likelihoods(observations)
            )
            expected[0] += every.gamma[0]
            expected[1] += every.xi
            for t, symbol in enumerate(observations):
                expected[2][:, symbol] += every.gamma[t]
        for found, reference in zip((starts, moves, emissions), expected, strict=True):
            np.testing.assert_allclose(found, reference)

    def test_a_state_that_is_never_visited_keeps_its_rows(self) -> None:
        model = Model(
            ("here", "nowhere"),
            ("x", "y"),
            [1, 0],
            [[1, 0], [0.3, 0.7]],
            [[0.5, 0.5], [0.9, 0.1]],
        )
        learned = baum_welch(model, [np.array([0, 1, 1])], 5).model
        np.testing.assert_array_equal(learned.transition[1], [0.3, 0.7])
        np.testing.assert_array_equal(learned.emission[1], [0.9, 0.1])
        np.testing.assert_allclose(learned.emission[0], [1 / 3, 2 / 3])


class KnownModel(unittest.TestCase):
    def test_a_single_state_learns_the_frequencies(self) -> None:
        """With one state the model is a die, and one step gives the frequency of each face."""
        rolls = np.array([0, 1, 1, 2, 2, 2])
        start = random_model("a", "xyz", np.random.default_rng(0))
        fit = baum_welch(start, [rolls])
        self.assertTrue(fit.converged)
        np.testing.assert_allclose(fit.model.emission, [[1 / 6, 2 / 6, 3 / 6]])

    def test_the_loaded_die_is_found_again_from_its_rolls(self) -> None:
        """2,000 rolls, two random starts: the learned tables are near the true ones and fit the data better."""
        dice = load_model("dice")
        rng = np.random.default_rng(2026)
        _, rolls = dice.sample(2000, rng)
        best, fits = best_of_restarts(
            dice.states, dice.symbols, [rolls], 2, rng, 200, 1e-3
        )
        self.assertEqual(len(fits), 2)
        self.assertGreater(best.history[-1], log_likelihood(dice, rolls))
        learned = aligned(best.model, dice)
        np.testing.assert_allclose(learned.transition, dice.transition, atol=0.1)
        np.testing.assert_allclose(learned.emission, dice.emission, atol=0.12)

    def test_swapping_the_states_changes_nothing_but_their_names(self) -> None:
        """The same model with its states in another order gives the same likelihood and aligns back."""
        coffee = load_model("coffee")
        _, noises = coffee.sample(100, np.random.default_rng(4))
        shuffled = coffee.reorder([2, 0, 1])
        self.assertAlmostEqual(
            log_likelihood(coffee, noises), log_likelihood(shuffled, noises)
        )
        back = aligned(shuffled, coffee)
        self.assertEqual(back.states, coffee.states)
        np.testing.assert_array_equal(back.transition, coffee.transition)

    def test_no_sequence_is_an_error(self) -> None:
        with self.assertRaisesRegex(ValueError, "no sequence"):
            baum_welch(load_model("dice"), [])


if __name__ == "__main__":
    unittest.main()
