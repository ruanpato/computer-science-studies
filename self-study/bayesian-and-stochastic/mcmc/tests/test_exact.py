"""The exact answers: closed forms against quadrature, and both against SciPy."""

import math
import unittest

import numpy as np

try:
    from scipy import integrate, optimize, stats
except ImportError:
    raise unittest.SkipTest(
        "SciPy is not installed; the container image has it"
    ) from None

from mcmc.diagnostics import rank_normal
from mcmc.exact import marginal
from mcmc.models import Hills, Mugs, Pastel, Ridge, Shelf, load_model, surface


class Exact(unittest.TestCase):
    def assert_matches(self, exact, reference) -> None:
        """Mean, standard deviation and five quantiles against a frozen distribution of scipy.stats."""
        self.assertAlmostEqual(exact.mean, reference.mean(), places=9)
        self.assertTrue(math.isclose(exact.sd, reference.std(), rel_tol=1e-9))
        for q in (0.01, 0.025, 0.5, 0.975, 0.99):
            found, expected = exact.quantile(q), reference.ppf(q)
            close = math.isclose(found, expected, rel_tol=1e-5, abs_tol=1e-9)
            self.assertTrue(close, q)

    def test_the_share_of_broken_mugs_is_a_beta(self) -> None:
        """Beta(17, 13), from the conjugate update of the beta-binomial work."""
        self.assert_matches(Mugs().exact[0], stats.beta(17, 13))
        self.assertEqual((Mugs().posterior.a, Mugs().posterior.b), (17, 13))

    def test_the_mean_is_a_student_t_and_the_variance_an_inverse_gamma(self) -> None:
        model = Pastel()
        mean, variance = model.exact
        spread = math.sqrt(model.b / (model.a * model.k))
        self.assert_matches(mean, stats.t(2 * model.a, model.m, spread))
        self.assert_matches(variance, stats.invgamma(model.a, scale=model.b))

    def test_the_conjugate_formulas_against_a_double_integral(self) -> None:
        """The density that the samplers see, integrated over both coordinates, has the means of the formulas."""
        model = Pastel()

        def integral(weight) -> float:
            def inside(level: float, mean: float) -> float:
                x = np.array([[mean, level]])
                return weight(mean, level) * math.exp(model.log_density(x)[0] + 75)

            return integrate.dblquad(inside, 90, 145, 2, 8.5, epsabs=0, epsrel=1e-8)[0]

        total = integral(lambda mean, level: 1)
        mean = integral(lambda mean, level: mean) / total
        variance = integral(lambda mean, level: math.exp(level)) / total
        self.assertAlmostEqual(mean, model.exact[0].mean, places=5)
        self.assertAlmostEqual(variance, model.exact[1].mean, places=2)

    def test_the_logistic_posterior_against_adaptive_quadrature(self) -> None:
        """The grid of 401 by 401 points against scipy.integrate.dblquad, for the mean and the variance of both."""
        model = Shelf()
        peak = model.log_density(model.centre[None])[0]

        def integral(weight) -> float:
            def inside(b: float, a: float) -> float:
                level = model.log_density(np.array([[a, b]]))[0] - peak
                return weight(a, b) * math.exp(level)

            return integrate.dblquad(inside, -5, 4, -10, 3, epsabs=0, epsrel=1e-7)[0]

        total = integral(lambda a, b: 1)
        for k, exact in enumerate(model.exact):
            mean = integral(lambda a, b, k=k: (a, b)[k]) / total
            square = integral(lambda a, b, k=k: (a, b)[k] ** 2) / total
            self.assertAlmostEqual(exact.mean, mean, places=6)
            self.assertAlmostEqual(exact.sd, math.sqrt(square - mean**2), places=6)

    def test_the_grid_holds_the_whole_logistic_posterior(self) -> None:
        """At the edges of the rectangle the density is below 1e-9 of the peak, and the peak is the one that
        scipy.optimize finds."""
        model = Shelf()
        a, b, level = model.grids()
        edges = np.concatenate([level[0], level[-1], level[:, 0], level[:, -1]])
        self.assertLess(edges.max() - level.max(), math.log(1e-9))
        found = optimize.minimize(
            lambda x: -model.log_density(x[None])[0],
            model.centre,
            jac=lambda x: -model.gradient(x[None])[0],
        )
        top = np.unravel_index(level.argmax(), level.shape)
        self.assertAlmostEqual(found.x[0], a[top[0]], delta=0.03)
        self.assertAlmostEqual(found.x[1], b[top[1]], delta=0.04)

    def test_the_ridge_and_the_hills(self) -> None:
        self.assert_matches(Ridge().exact[0], stats.norm())
        x = np.array([[0.3, -0.7], [2.0, 1.5]])
        reference = stats.multivariate_normal([0, 0], [[1, 0.95], [0.95, 1]])
        ours, theirs = Ridge().log_density(x), reference.logpdf(x)
        self.assertAlmostEqual(ours[0] - ours[1], theirs[0] - theirs[1])
        hills = Hills().exact[0]
        self.assertAlmostEqual(hills.mean, 0)
        self.assertAlmostEqual(hills.sd**2, 37)

    def test_a_density_with_the_wrong_size_is_divided_by_it(self) -> None:
        grid = np.linspace(-10, 14, 3001)
        found = marginal(grid, stats.norm.logpdf(grid, 2, 1.5) + 400)
        self.assertAlmostEqual(found.mean, 2)
        self.assertAlmostEqual(found.sd, 1.5)
        self.assertAlmostEqual(found.interval()[1], 2 + 1.5 * 1.959964, places=4)


class Ranks(unittest.TestCase):
    def test_the_ranks_of_scipy(self) -> None:
        """The normal scores against scipy.stats.rankdata and norm.ppf, with ties."""
        values = np.random.default_rng(1).integers(0, 50, (3, 40))
        ranks = stats.rankdata(values, axis=None).reshape(values.shape)
        expected = stats.norm.ppf((ranks - 3 / 8) / (values.size + 1 / 4))
        np.testing.assert_allclose(rank_normal(values), expected, atol=1e-12)


class Maps(unittest.TestCase):
    def test_a_map_needs_two_coordinates(self) -> None:
        with self.assertRaisesRegex(ValueError, "use pastel, shelf or ridge"):
            surface(load_model("mugs"), 10, 10)
        chart = surface(load_model("shelf"), 60, 50)
        self.assertEqual(chart.density.shape, (50, 60))
        self.assertEqual(chart.density.max(), 1)


if __name__ == "__main__":
    unittest.main()
