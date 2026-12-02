"""The diagnostics on chains whose autocorrelation is known, and on chains that are wrong on purpose."""

import math
import unittest

import numpy as np

from mcmc.diagnostics import (
    autocorrelation,
    autocovariance,
    effective_size,
    rank_normal,
    rank_rhat,
    rhat,
    split,
    standard_error,
)


def autoregressive(
    phi: float, chains: int, length: int, rng: np.random.Generator
) -> np.ndarray:
    """x_t = phi x_(t-1) + noise, with variance 1 and autocorrelation phi^k."""
    noise = math.sqrt(1 - phi * phi) * rng.standard_normal((chains, length))
    values = np.empty((chains, length))
    now = rng.standard_normal(chains)
    for t in range(length):
        now = phi * now + noise[:, t]
        values[:, t] = now
    return values


class Autocorrelation(unittest.TestCase):
    def test_the_transform_gives_the_same_as_the_definition(self) -> None:
        rng = np.random.default_rng(1)
        for length in (5, 64, 301):
            values = rng.standard_normal((3, length)).cumsum(axis=1)
            centred = values - values.mean(axis=1, keepdims=True)
            for lag, found in enumerate(autocovariance(values).T):
                direct = (centred[:, : length - lag] * centred[:, lag:]).sum(axis=1)
                np.testing.assert_allclose(found, direct / length, atol=1e-10)

    def test_a_known_process(self) -> None:
        rng = np.random.default_rng(2)
        values = autoregressive(0.8, 100, 5000, rng)
        exact = 0.8 ** np.arange(11)
        np.testing.assert_allclose(autocorrelation(values, 10), exact, atol=0.015)


class EffectiveSize(unittest.TestCase):
    def test_the_known_process_has_a_known_size(self) -> None:
        """The sum 1 + 2 (phi + phi^2 + ...) is (1 + phi) / (1 - phi). Alternating chains, with a negative phi, know
        the mean better than independent draws would."""
        rng = np.random.default_rng(3)
        for phi in (-0.5, 0.0, 0.5, 0.9):
            values = autoregressive(phi, 4, 50_000, rng)
            exact = values.size * (1 - phi) / (1 + phi)
            self.assertAlmostEqual(effective_size(values) / exact, 1, delta=0.1)

    def test_the_standard_error_is_the_spread_of_the_means(self) -> None:
        """400 repetitions of 4 chains of 1,000 draws: the means vary as much as the standard error says, within
        4.5 sqrt(2 / 400) = 0.32."""
        rng = np.random.default_rng(4)
        values = autoregressive(0.7, 1600, 1000, rng).reshape(400, 4, 1000)
        ratios = [one.mean() / standard_error(one) for one in values]
        self.assertAlmostEqual(np.mean(np.square(ratios)), 1, delta=0.32)

    def test_chains_that_disagree_are_worth_a_few_draws(self) -> None:
        rng = np.random.default_rng(5)
        values = rng.standard_normal((4, 5000)) + np.array([[0], [0], [5], [5]])
        self.assertLess(effective_size(values), 10)

    def test_a_constant_is_known_at_once(self) -> None:
        self.assertEqual(effective_size(np.ones((2, 10))), 20)
        self.assertEqual(rhat(np.ones((2, 10))), 1)


class Rhat(unittest.TestCase):
    def test_four_chains_by_hand(self) -> None:
        """Two chains 0, 2, 0, 2 and 2, 4, 2, 4. The halves have means 1, 1, 3, 3, whose variance is 4/3, and variance
        2 inside. With n = 2, R-hat is sqrt((2 / 2 + 4/3) / 2) = sqrt(7 / 6)."""
        values = np.array([[0, 2, 0, 2], [2, 4, 2, 4]])
        self.assertAlmostEqual(rhat(values), math.sqrt(7 / 6))

    def test_good_chains_are_close_to_one(self) -> None:
        rng = np.random.default_rng(6)
        for phi in (0.0, 0.5, 0.9):
            values = autoregressive(phi, 4, 20_000, rng)
            self.assertLess(abs(rhat(values) - 1), 0.005)
            self.assertLess(abs(rank_rhat(values) - 1), 0.005)

    def test_a_drift_disagrees_with_itself(self) -> None:
        """Four chains that climb from 0 to 5 together agree with each other, and only the halves differ. They have means
        1.25 and 3.75 and variance 1 + 2.5^2 / 12, and the variance of those 8 means is 1.25^2 * 8 / 7."""
        rng = np.random.default_rng(7)
        values = rng.standard_normal((4, 1000)) + np.linspace(0, 5, 1000)
        within = 1 + 2.5**2 / 12
        exact = math.sqrt((within + 1.25**2 * 8 / 7) / within)
        self.assertAlmostEqual(rhat(values), exact, delta=0.03)

    def test_only_the_ranks_see_a_different_spread(self) -> None:
        """Chains with the same mean and different spreads pass the plain R-hat and fail the one of the ranks."""
        rng = np.random.default_rng(8)
        values = rng.standard_normal((4, 5000)) * np.array([[1], [1], [1], [4]])
        self.assertLess(rhat(values), 1.005)
        self.assertGreater(rank_rhat(values), 1.05)

    def test_only_the_ranks_survive_heavy_tails(self) -> None:
        """Cauchy draws have no variance, and one far draw decides the plain R-hat. A chain moved by 3 is plain to see
        in the ranks."""
        rng = np.random.default_rng(9)
        values = rng.standard_cauchy((4, 5000)) + np.array([[0], [0], [0], [3]])
        self.assertLess(rhat(values), 1.01)
        self.assertGreater(rank_rhat(values), 1.1)

    def test_the_ranks_are_shared_by_equal_draws(self) -> None:
        values = np.array([[3, 1, 1, 7], [3, 3, 9, 1]])
        ranked = rank_normal(values)
        self.assertEqual(ranked[0, 1], ranked[1, 3])
        self.assertAlmostEqual(float(ranked.sum()), 0, delta=0.5)
        order = np.argsort(values.ravel(), kind="stable")
        self.assertTrue((np.diff(ranked.ravel()[order]) >= 0).all())

    def test_halves_of_an_odd_chain_drop_the_middle(self) -> None:
        halves = split(np.arange(10).reshape(2, 5))
        self.assertEqual(halves.tolist(), [[0, 1], [5, 6], [3, 4], [8, 9]])

    def test_too_few_draws_are_refused(self) -> None:
        for values in (np.zeros(5), np.zeros((2, 3))):
            with self.assertRaisesRegex(ValueError, "at least 4 draws"):
                rhat(values)


if __name__ == "__main__":
    unittest.main()
