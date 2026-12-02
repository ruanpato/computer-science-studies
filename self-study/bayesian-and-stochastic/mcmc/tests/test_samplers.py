"""The samplers against distributions whose answer is known, and the tuning of their step."""

import math
import unittest

import numpy as np

from mcmc.diagnostics import autocorrelation, standard_error
from mcmc.finite import cat_table
from mcmc.models import MODELS, Mugs, Pastel, Ridge, load_model
from mcmc.report import SAMPLERS, Plan, comparisons, health, sample
from mcmc.samplers import (
    categorical,
    gibbs,
    hamiltonian,
    metropolis,
    table_updates,
    tuned,
)


def normal(x: np.ndarray) -> np.ndarray:
    return -(x**2).sum(axis=1) / 2


class Posteriors(unittest.TestCase):
    def test_every_sampler_agrees_with_every_exact_answer(self) -> None:
        """The four posteriors with one hill, three samplers, fixed seeds: mean, variance and both ends of the interval
        within 4.5 Monte Carlo standard errors, and R-hat below 1.01."""
        for name in ("mugs", "pastel", "shelf", "ridge"):
            model = load_model(name)
            for sampler in SAMPLERS:
                if sampler == "gibbs" and name in ("mugs", "shelf"):
                    continue
                draws = 4000 if sampler == "hmc" else 20_000
                run = sample(model, Plan(sampler, draws=draws))
                for one in comparisons(model, run):
                    self.assertTrue(one.agrees, f"{sampler}: {one}")
                for one in health(model, run):
                    self.assertLess(max(one.rhat, one.rank_rhat), 1.01, one)

    def test_metropolis_on_the_probability_itself(self) -> None:
        """Beta(17, 13) without the change of variable: a step outside 0 and 1 has density zero and is rejected."""
        model = Mugs()
        a, b = model.posterior.a, model.posterior.b

        def log_density(x: np.ndarray) -> np.ndarray:
            p = x[:, 0]
            inside = (p > 0) & (p < 1)
            safe = np.where(inside, p, 0.5)
            value = (a - 1) * np.log(safe) + (b - 1) * np.log1p(-safe)
            return np.where(inside, value, -np.inf)

        rng = np.random.default_rng(1)
        start = rng.uniform(0.2, 0.9, (4, 1))
        draws = metropolis(log_density, start, 20_000, 0.25, rng).draws[:, 1000:, 0]
        self.assertTrue(((draws > 0) & (draws < 1)).all())
        error = standard_error(draws)
        self.assertLess(abs(draws.mean() - model.posterior.mean), 4.5 * error)
        squares = (draws - model.posterior.mean) ** 2
        gap = abs(squares.mean() - model.posterior.variance)
        self.assertLess(gap, 4.5 * standard_error(squares))

    def test_the_monte_carlo_errors_are_the_spread_of_many_runs(self) -> None:
        """300 chains at once, each one a run of its own from an exact draw: the variance of their means is the one that
        the effective size promises. A variance of 300 values is known to sqrt(2 / 300) = 0.08, 4.5 times is 0.37."""
        rng = np.random.default_rng(2)
        model = Ridge()
        start = rng.multivariate_normal([0, 0], [[1, 0.95], [0.95, 1]], 300)
        for run in (
            gibbs(model.updates(), start, 4000, rng),
            hamiltonian(model.log_density, model.gradient, start, 2000, 0.3, rng),
            metropolis(model.log_density, start, 20_000, 1.0, rng),
        ):
            x = run.draws[..., 0]
            promised = np.mean([standard_error(one[None]) ** 2 for one in x])
            self.assertAlmostEqual(x.mean(axis=1).var() / promised, 1, delta=0.37)


class Hastings(unittest.TestCase):
    def test_steps_that_multiply_need_the_correction(self) -> None:
        """A Gamma(3) with multiplicative steps: with the factor y / x the mean is 3. Without it the chain draws from
        the density over x, a Gamma(2), and the mean is 2."""

        def log_density(x: np.ndarray) -> np.ndarray:
            return 2 * np.log(x[:, 0]) - x[:, 0]

        for correct, mean in ((True, 3), (False, 2)):
            rng = np.random.default_rng(3)
            run = metropolis(
                log_density,
                np.full((4, 1), 3.0),
                20_000,
                1.2,
                rng,
                multiplicative=True,
                correct=correct,
            )
            draws = run.draws[:, 500:, 0]
            self.assertLess(abs(draws.mean() - mean), 4.5 * standard_error(draws))

    def test_the_acceptance_rate_of_a_normal_is_known(self) -> None:
        """For a standard normal and steps of size s, the share accepted is 2 arctan(2 / s) / pi."""
        rng = np.random.default_rng(4)
        for scale in (0.5, 2.4, 8.0):
            start = rng.standard_normal((50, 1))
            run = metropolis(normal, start, 8000, scale, rng)
            exact = 2 * math.atan(2 / scale) / math.pi
            self.assertAlmostEqual(run.acceptance, exact, delta=0.01)
            same = (np.diff(run.draws, axis=1) == 0).mean()
            self.assertAlmostEqual(1 - same, run.acceptance, delta=0.001)


class Tuning(unittest.TestCase):
    def test_the_tuning_reaches_the_share_from_far_away(self) -> None:
        """From a scale 100 times too small or too large, the fixed scale accepts between 35% and 53%, with 44% as
        the target, and the draws still agree with the closed form."""
        model = Mugs()
        for first in (0.02, 200.0):
            rng = np.random.default_rng(5)

            def block(
                state: np.ndarray,
                draws: int,
                scale: float,
                rng: np.random.Generator = rng,
            ):
                return metropolis(
                    model.log_density, state, draws, scale, rng, model.widths
                )

            start = model.start(4, rng)
            run = tuned(block, start, 10_000, 2000, first, 0.44)
            self.assertGreater(run.acceptance, 0.35)
            self.assertLess(run.acceptance, 0.53)
            self.assertEqual(run.draws.shape, (4, 10_000, 1))
            self.assertTrue(all(one.agrees for one in comparisons(model, run)))

    def test_a_fixed_scale_is_kept(self) -> None:
        run = sample(Mugs(), Plan(scale=0.7, draws=200))
        self.assertEqual((run.scale, run.evaluations), (0.7, 1201))

    def test_the_same_seed_gives_the_same_draws(self) -> None:
        for sampler in SAMPLERS:
            one, two = (
                sample(Pastel(), Plan(sampler, draws=200, seed=9)).draws
                for _ in range(2)
            )
            np.testing.assert_array_equal(one, two)


class Gibbs(unittest.TestCase):
    def test_the_autocorrelation_on_the_ridge_is_rho_to_twice_the_lag(self) -> None:
        """Theory says rho^2 at lag 1 for each coordinate after a sweep. 400 chains of 5,000 draws give it to 0.01."""
        rng = np.random.default_rng(6)
        for rho in (0.5, 0.95, -0.8):
            covariance = [[1, rho], [rho, 1]]
            start = rng.multivariate_normal([0, 0], covariance, 400)
            run = gibbs(Ridge(rho).updates(), start, 5000, rng)
            found = autocorrelation(run.draws[..., 0], 3)
            exact = [rho ** (2 * lag) for lag in range(4)]
            np.testing.assert_allclose(found, exact, atol=0.01)

    def test_discrete_variables_of_a_small_network(self) -> None:
        """Rain, window and wet cat: the share of every combination is its joint probability, and a variable that is
        observed stays fixed when its update is not in the list."""
        joint = cat_table()
        rng = np.random.default_rng(7)
        run = gibbs(table_updates(joint), np.zeros((8, 3)), 20_000, rng, warmup=100)
        cells = run.draws.astype(int)
        for cell in np.ndindex(joint.shape):
            hit = (cells == cell).all(axis=2).astype(float)
            gap = abs(hit.mean() - joint[cell])
            self.assertLess(gap, 4.5 * standard_error(hit), cell)
        # P(rain | wet cat), by enumeration and by Gibbs with the cat always wet.
        exact = joint[1, :, 1].sum() / joint[:, :, 1].sum()
        start = np.tile([0.0, 0.0, 1.0], (8, 1))
        run = gibbs(table_updates(joint)[:2], start, 20_000, rng, warmup=100)
        self.assertTrue((run.draws[..., 2] == 1).all())
        rain = run.draws[..., 0]
        self.assertLess(abs(rain.mean() - exact), 4.5 * standard_error(rain))

    def test_categorical_draws_in_proportion_to_the_weights(self) -> None:
        """Weights far from 1 in size, some of them zero, with a different row for each draw."""
        rng = np.random.default_rng(8)
        log_weights = np.log(np.array([[1.0, 0.0, 3.0, 4.0]]) + 1e-300) - 900
        log_weights[0, 1] = -np.inf
        draws = categorical(np.repeat(log_weights, 100_000, axis=0), rng)
        shares = np.bincount(draws, minlength=4) / len(draws)
        self.assertEqual(shares[1], 0)
        np.testing.assert_allclose(shares, [1 / 8, 0, 3 / 8, 1 / 2], atol=0.007)
        certain = np.array([[-np.inf, 0.0], [5.0, -np.inf]])
        self.assertEqual(categorical(certain, rng).tolist(), [1, 0])


class Hamiltonian(unittest.TestCase):
    def test_gradients_against_differences(self) -> None:
        """Each model, at random places, against the slope between two points 2e-5 apart."""
        rng = np.random.default_rng(10)
        for name in MODELS:
            model = load_model(name)
            x = model.start(20, rng)
            slopes = []
            for unit in np.eye(x.shape[1]) * 1e-5:
                rise = model.log_density(x + unit) - model.log_density(x - unit)
                slopes.append(rise / 2e-5)
            gradient = model.gradient(x)
            np.testing.assert_allclose(
                gradient, np.stack(slopes, axis=1), rtol=1e-5, atol=1e-5
            )

    def test_tiny_steps_are_always_accepted_and_huge_ones_never(self) -> None:
        """The leapfrog keeps the energy when its steps are small. On a normal it blows up with steps above 2."""
        rng = np.random.default_rng(11)

        def slope(x: np.ndarray) -> np.ndarray:
            return -x

        start = rng.standard_normal((20, 2))
        small = hamiltonian(normal, slope, start, 200, 0.01, rng)
        self.assertGreater(small.acceptance, 0.999)
        huge = hamiltonian(normal, slope, start, 200, 5.0, rng, leaps=200)
        self.assertEqual(huge.acceptance, 0)
        np.testing.assert_array_equal(huge.draws[:, -1], start)


class Refusals(unittest.TestCase):
    def test_wrong_requests_say_what_is_wrong(self) -> None:
        rng = np.random.default_rng(12)
        start = np.zeros((2, 1))

        def nowhere(x: np.ndarray) -> np.ndarray:
            return np.full(len(x), -np.inf)

        cases = [
            (lambda: metropolis(normal, start, 10, 0, rng), "scale must be above 0"),
            (lambda: metropolis(nowhere, start, 10, 1, rng), "density is zero"),
            (lambda: metropolis(normal, np.zeros(2), 10, 1, rng), "one row per chain"),
            (
                lambda: hamiltonian(normal, normal, start, 10, 1, rng, leaps=0),
                "at least 1 leap",
            ),
            (lambda: sample(Mugs(), Plan("gibbs")), "no Gibbs sampler"),
            (lambda: sample(Mugs(), Plan("slice")), "use metropolis, gibbs, hmc"),
            (lambda: sample(Pastel(), Plan("gibbs", scale=1)), "no scale"),
        ]
        for call, message in cases:
            with self.assertRaisesRegex(ValueError, message):
                call()


if __name__ == "__main__":
    unittest.main()
