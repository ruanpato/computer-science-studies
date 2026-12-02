"""Why the samplers work, on a few states: the transition matrix written down and its stationary distribution."""

import unittest

import numpy as np

import mcmc  # noqa: F401  (puts the neighbouring works on the path)
from markov.stationary import balance_gap, by_linear_solve
from mcmc.finite import cat_table, gibbs_matrix, metropolis_matrix, snacks
from mcmc.samplers import metropolis


class Finite(unittest.TestCase):
    def test_metropolis_has_the_target_for_any_proposal(self) -> None:
        """200 random targets with random proposals that are not symmetric: detailed balance holds, and the stationary
        distribution is the target. The size of the weights does not matter."""
        rng = np.random.default_rng(1)
        for _ in range(200):
            n = int(rng.integers(2, 8))
            weights = rng.exponential(size=n) * 10.0 ** rng.integers(-3, 4)
            proposal = rng.dirichlet(np.ones(n), size=n)
            moves = metropolis_matrix(weights, proposal)
            target = weights / weights.sum()
            np.testing.assert_allclose(moves.sum(axis=1), 1)
            self.assertLess(balance_gap(moves, target), 1e-15)
            np.testing.assert_allclose(by_linear_solve(moves), target, atol=1e-10)

    def test_without_the_proposal_in_the_ratio_the_target_is_missed(self) -> None:
        """A proposal that prefers the first state, with the acceptance of a symmetric one."""
        target = np.array([0.2, 0.3, 0.5])
        proposal = np.array([[0.2, 0.4, 0.4], [0.8, 0.1, 0.1], [0.8, 0.1, 0.1]])
        accept = np.minimum(1, target / target[:, None])
        moves = proposal * accept
        np.fill_diagonal(moves, 0)
        moves += np.diag(1 - moves.sum(axis=1))
        self.assertGreater(np.abs(by_linear_solve(moves) - target).max(), 0.1)

    def test_each_gibbs_update_keeps_the_joint_distribution(self) -> None:
        """Each update alone satisfies detailed balance and cannot leave its line. A whole sweep reaches everything and
        has the joint as its stationary distribution, although the sweep itself is not reversible."""
        rng = np.random.default_rng(2)
        for joint in (cat_table(), rng.dirichlet(np.ones(24)).reshape(2, 3, 4)):
            target = joint.ravel()
            sweep = np.eye(len(target))
            for axis in range(joint.ndim):
                moves = gibbs_matrix(joint, axis)
                self.assertLess(balance_gap(moves, target), 1e-15)
                np.testing.assert_allclose(target @ moves, target)
                with self.assertRaisesRegex(ValueError, "closed classes"):
                    by_linear_solve(moves)
                sweep = sweep @ moves
            np.testing.assert_allclose(by_linear_solve(sweep), target, atol=1e-12)
            self.assertGreater(balance_gap(sweep, target), 1e-4)

    def test_the_sampler_finds_the_same_weights(self) -> None:
        """The Metropolis of the other models, on a density made of three steps of heights 1, 2 and 3: the share of the
        draws on each step is its weight over 6."""
        chain, target = snacks()

        def log_density(x: np.ndarray) -> np.ndarray:
            place = np.floor(x[:, 0]).astype(int)
            inside = (place >= 0) & (place <= 2)
            weights = np.where(inside, np.clip(place, 0, 2) + 1.0, 1.0)
            return np.where(inside, np.log(weights), -np.inf)

        rng = np.random.default_rng(3)
        run = metropolis(log_density, np.full((20, 1), 1.5), 20_000, 1.5, rng)
        shares = np.bincount(np.floor(run.draws).astype(int).ravel()) / run.draws.size
        np.testing.assert_allclose(shares, target, atol=0.01)
        self.assertEqual(chain.states, ("tuna", "cheese", "pastel"))


if __name__ == "__main__":
    unittest.main()
