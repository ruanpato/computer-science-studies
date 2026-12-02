"""The stationary distribution by linear solve, by power iteration and by following the chain."""

import unittest

import numpy as np
from test_chain import random_chain

from markov.chain import Chain, classes, concentrated, load_chain, period
from markov.stationary import (
    balance_gap,
    by_linear_solve,
    by_power_iteration,
    frequencies,
    frequency_errors,
    second_modulus,
    total_variation,
)


class Distribution(unittest.TestCase):
    def test_two_states_have_a_closed_form(self) -> None:
        """Leaving the first state with probability a and the second with b, the shares are b and a over a + b."""
        for a, b in ((0.2, 0.4), (0.01, 0.9), (1.0, 1.0), (0.5, 0.5)):
            table = np.array([[1 - a, a], [b, 1 - b]])
            expected = np.array([b, a]) / (a + b)
            np.testing.assert_allclose(by_linear_solve(table), expected)

    def test_solve_and_power_iteration_agree_on_random_chains(self) -> None:
        """300 random chains with one closed class. The lazy iteration settles on all of them, the plain one on the
        ones without a period, and both end at the linear solve."""
        rng = np.random.default_rng(4)
        periodic = compared = 0
        while compared < 300:
            chain = random_chain(rng)
            closed = [m for m, is_closed in classes(chain.transition) if is_closed]
            lazy_table = (chain.transition + np.eye(len(chain))) / 2
            if len(closed) > 1 or second_modulus(lazy_table) > 0.99:
                continue
            compared += 1
            pi = by_linear_solve(chain.transition)
            np.testing.assert_allclose(pi @ chain.transition, pi, atol=1e-12)
            start = concentrated(len(chain), 0)
            lazy = by_power_iteration(chain.transition, start, 1e-14, lazy=True)
            self.assertTrue(lazy.converged)
            np.testing.assert_allclose(lazy.distribution, pi, atol=1e-11)
            if period(chain.transition, closed[0]) > 1:
                periodic += 1
                continue
            if second_modulus(chain.transition) < 0.99:
                plain = by_power_iteration(chain.transition, start, 1e-14)
                np.testing.assert_allclose(plain.distribution, pi, atol=1e-11)
        self.assertGreater(periodic, 5)

    def test_two_closed_classes_have_no_single_answer(self) -> None:
        with self.assertRaisesRegex(ValueError, "2 closed classes"):
            by_linear_solve(load_chain("paperwork").transition)

    def test_the_periodic_elevator_never_settles_without_a_coin(self) -> None:
        elevator = load_chain("elevator").transition
        start = concentrated(4, 0)
        self.assertFalse(by_power_iteration(elevator, start, limit=2000).converged)
        lazy = by_power_iteration(elevator, start, lazy=True)
        expected = np.array([1, 2, 2, 1]) / 6
        np.testing.assert_allclose(lazy.distribution, expected, atol=1e-11)

    def test_the_distance_never_grows(self) -> None:
        """One more step never takes a distribution away from the stationary one, on 100 random chains."""
        rng = np.random.default_rng(5)
        for _ in range(100):
            chain = random_chain(rng, arrows=1.0)
            pi = by_linear_solve(chain.transition)
            now = concentrated(len(chain), 0)
            distances = []
            for _ in range(20):
                distances.append(total_variation(now, pi))
                now = now @ chain.transition
            self.assertLessEqual(np.diff(distances).max(), 1e-15)

    def test_detailed_balance(self) -> None:
        """Symmetric flows give chains that satisfy it; the cat, who hunts before the mug and never after, does not."""
        rng = np.random.default_rng(6)
        for _ in range(50):
            flow = rng.random((4, 4))
            flow += flow.T
            table = flow / flow.sum(axis=1, keepdims=True)
            pi = by_linear_solve(table)
            np.testing.assert_allclose(pi, flow.sum(axis=1) / flow.sum())
            self.assertLess(balance_gap(table, pi), 1e-15)
        cat = load_chain("cat").transition
        self.assertGreater(balance_gap(cat, by_linear_solve(cat)), 0.05)


class LongRun(unittest.TestCase):
    def test_frequencies_agree_with_the_stationary_distribution(self) -> None:
        """Every chain of the folder with one closed class, 200,000 steps and a fixed seed."""
        for name in ("weather", "cat", "elevator"):
            chain = load_chain(name)
            pi = by_linear_solve(chain.transition)
            path = chain.simulate(200_000, np.random.default_rng(2026), 0)
            gaps = np.abs(frequencies(path, len(chain)) - pi)
            errors = frequency_errors(chain.transition, pi, 200_000)
            self.assertTrue((gaps <= 4.5 * errors).all(), name)

    def test_the_standard_error_is_the_spread_of_many_trajectories(self) -> None:
        """400 trajectories of 2,000 steps: the squared distances in standard errors average 1. The average of 400
        squares of normals has a standard deviation of sqrt(2 / 400) = 0.07, so 0.32 is 4.5 of them."""
        rng = np.random.default_rng(8)
        for name in ("weather", "cat", "elevator"):
            chain = load_chain(name)
            pi = by_linear_solve(chain.transition)
            errors = frequency_errors(chain.transition, pi, 2000)
            squares = []
            for _ in range(400):
                shares = frequencies(chain.simulate(2000, rng, 0), len(chain))
                squares.append(((shares - pi) / errors) ** 2)
            np.testing.assert_allclose(np.mean(squares, axis=0), 1.0, atol=0.32)

    def test_independent_steps_have_the_usual_error(self) -> None:
        """When every row is the same the steps are independent, and the formula gives sqrt(pi (1 - pi) / n)."""
        row = np.array([0.2, 0.3, 0.5])
        chain = Chain(("a", "b", "c"), np.tile(row, (3, 1)))
        errors = frequency_errors(chain.transition, row, 100)
        np.testing.assert_allclose(errors, np.sqrt(row * (1 - row) / 100))

    def test_the_error_of_any_function_of_the_state(self) -> None:
        """The autocovariances added one by one, against the closed form, for a function of the cat's state."""
        cat = load_chain("cat").transition
        pi = by_linear_solve(cat)
        f = np.array([0.0, 1.0, 5.0, 25.0])
        g = f - pi @ f
        lag = [pi @ (g * (np.linalg.matrix_power(cat, k) @ g)) for k in range(60)]
        expected = np.sqrt((lag[0] + 2 * sum(lag[1:])) / 1000)
        found = frequency_errors(cat, pi, 1000, f[:, None])
        self.assertAlmostEqual(float(found[0]), expected, places=12)


if __name__ == "__main__":
    unittest.main()
