"""The mixture of Gaussians: densities and steps by hand, the growth of the likelihood, and the two limits that tie it
to k-means and to hidden Markov models."""

import unittest
from math import exp, log, pi, sqrt

import numpy as np

from clusters.data import SOCKS, socks
from clusters.kmeans import KMeans, lloyd, random_centres
from clusters.markov import forward_backward
from clusters.mixture import (
    SHAPES,
    GaussianMixture,
    Mixture,
    bic,
    em,
    equal_spheres,
    expectation,
    hard,
    log_gaussian,
    log_sum_exp,
    maximisation,
    parameter_count,
)
from clusters.selection import agreement


class Densities(unittest.TestCase):
    def test_a_gaussian_by_hand(self) -> None:
        """At its mean, with variances 4 and 1 and covariance 0, the density is 1/(4 pi); at two deviations along the
        first axis it is exp(-2) times that."""
        values = log_gaussian(
            np.array([[1.0, 1.0], [5.0, 1.0]]), np.ones(2), np.diag([4.0, 1.0])
        )
        np.testing.assert_allclose(np.exp(values), [1 / (4 * pi), exp(-2) / (4 * pi)])

    def test_a_correlated_gaussian_against_the_formula(self) -> None:
        """Cholesky gives what the inverse and the determinant give, over 50 random covariances of up to 6 features."""
        rng = np.random.default_rng(1)
        for _ in range(50):
            d = int(rng.integers(1, 7))
            root = rng.normal(size=(d, d + 2))
            S, m, X = root @ root.T, rng.normal(size=d), rng.normal(size=(9, d))
            quadratic = np.einsum("ij,jk,ik->i", X - m, np.linalg.inv(S), X - m)
            expected = -0.5 * (d * log(2 * pi) + np.linalg.slogdet(S)[1] + quadratic)
            np.testing.assert_allclose(log_gaussian(X, m, S), expected, rtol=1e-7)

    def test_a_sum_of_tiny_numbers(self) -> None:
        """ln(exp(-1000) + exp(-1000)) is -1000 + ln 2, though exp(-1000) is 0 in floating point."""
        self.assertAlmostEqual(
            float(log_sum_exp(np.array([-1000.0, -1000.0]))), -1000 + log(2)
        )

    def test_the_density_adds_up_to_one(self) -> None:
        """The mixture of the socks, summed over a fine mesh that covers it."""
        step = 0.05
        x, y = np.arange(-8, 16, step), np.arange(-6, 16, step)
        points = np.column_stack([np.repeat(x, len(y)), np.tile(y, len(x))])
        total = np.exp(SOCKS.log_density(points)).sum() * step**2
        self.assertAlmostEqual(float(total), 1.0, places=5)

    def test_samples_have_the_moments_of_the_mixture(self) -> None:
        """The shares and the means of 100,000 socks are within 0.04 of the true ones."""
        X, z = SOCKS.sample(100_000, np.random.default_rng(2))
        for k in range(3):
            self.assertLess(abs(np.mean(z == k) - SOCKS.weights[k]), 0.01)
            gap = X[z == k].mean(axis=0) - SOCKS.means[k]
            self.assertLess(np.abs(gap).max(), 0.04)


class Steps(unittest.TestCase):
    def test_one_iteration_by_hand(self) -> None:
        """Samples at -1 and 1, two components with the same weight, the means -1 and 1 and the variance 1. The far
        component has exp(-2) times the density of the near one, so r = 1/(1 + exp(-2)) = 0.8808. The new means are
        1 - 2r and 2r - 1, and the new variances 1 - (2r - 1)^2."""
        X = np.array([[-1.0], [1.0]])
        start = Mixture(
            np.array([0.5, 0.5]), np.array([[-1.0], [1.0]]), np.ones((2, 1, 1))
        )
        responsibilities, log_likelihood = expectation(start, X)
        r = 1 / (1 + exp(-2))
        np.testing.assert_allclose(responsibilities, [[r, 1 - r], [1 - r, r]])
        density = (1 + exp(-2)) / (2 * sqrt(2 * pi))
        self.assertAlmostEqual(log_likelihood, 2 * log(density))
        new = maximisation(X, responsibilities)
        np.testing.assert_allclose(new.weights, [0.5, 0.5])
        np.testing.assert_allclose(new.means.ravel(), [1 - 2 * r, 2 * r - 1])
        np.testing.assert_allclose(new.covariances.ravel(), [1 - (2 * r - 1) ** 2] * 2)

    def test_the_three_shapes_of_one_covariance(self) -> None:
        """Four samples on the corners of a slanted box: the diagonal keeps the variances 4 and 0.625, and the sphere
        their mean."""
        X = np.array([[-2.0, -1.0], [2.0, -0.5], [-2.0, 0.5], [2.0, 1.0]])
        one = np.ones((4, 1))
        full, diagonal, sphere = (
            maximisation(X, one, shape).covariances[0] for shape in SHAPES
        )
        np.testing.assert_allclose(full, X.T @ X / 4)
        np.testing.assert_allclose(diagonal, np.diag([4.0, 0.625]))
        np.testing.assert_allclose(sphere, (4.0 + 0.625) / 2 * np.eye(2))
        self.assertNotEqual(full[0, 1], 0.0)

    def test_the_m_step_is_the_maximum(self) -> None:
        """The expected log-likelihood of the complete data, the sum of r ln(weight N), is lower for 200 mixtures near
        the one of the M step, for each shape."""
        rng = np.random.default_rng(3)
        X = socks(80).X
        responsibilities = rng.dirichlet([1, 1, 1], 80)
        for shape in SHAPES:
            best = maximisation(X, responsibilities, shape)
            value = np.sum(responsibilities * best.log_joint(X))
            for _ in range(200):
                weights = best.weights * np.exp(rng.normal(0, 0.05, 3))
                scales = np.exp(rng.normal(0, 0.05, 3))  # they keep the shape
                other = Mixture(
                    weights / weights.sum(),
                    best.means + rng.normal(0, 0.05, (3, 2)),
                    best.covariances * scales[:, np.newaxis, np.newaxis],
                )
                self.assertLess(np.sum(responsibilities * other.log_joint(X)), value)


class Learning(unittest.TestCase):
    def test_the_likelihood_never_falls(self) -> None:
        """From 60 random starts, with every shape and from 2 to 5 components, no iteration of EM lowers ln p(X) beyond
        rounding."""
        rng = np.random.default_rng(4)
        X = socks(200).X
        for i in range(60):
            k, shape = 2 + i % 4, SHAPES[i % 3]
            start = maximisation(X, hard(X, random_centres(X, k, rng)), shape, 0.05)
            fit = em(X, start, shape, max_iterations=80)
            gains = np.diff(fit.history)
            self.assertGreater(gains.min(), -1e-9 * abs(fit.history[-1]), (k, shape))
            self.assertGreater(fit.history[-1], fit.history[0])

    def test_the_three_clothes_lines_are_found(self) -> None:
        """With 5000 socks, the learned weights, means and covariances are close to the true ones, once the components
        are matched, and the likelihood is above that of the truth."""
        data = socks(5000, 1)
        model = GaussianMixture(3).fit(data.X)
        order = [
            int(np.argmin(np.sum((model.mixture_.means - m) ** 2, axis=1)))
            for m in SOCKS.means
        ]
        self.assertEqual(sorted(order), [0, 1, 2])
        for name, limit in (("weights", 0.03), ("means", 0.2), ("covariances", 0.4)):
            gap = getattr(model.mixture_, name)[order] - getattr(SOCKS, name)
            self.assertLess(np.abs(gap).max(), limit, name)
        truth = expectation(SOCKS, data.X)[1]
        self.assertGreater(model.best_.log_likelihood, truth)

    def test_long_clouds_need_covariances(self) -> None:
        """Over five sets of socks, the mixture recovers the lines with a Rand index above 0.85, and k-means never
        reaches 0.6."""
        for seed in range(5):
            data = socks(400, seed)
            ours = GaussianMixture(3).fit(data.X).predict(data.X)
            theirs = KMeans(3).fit(data.X).labels_
            self.assertGreater(agreement(data.y, ours).rand, 0.85)
            self.assertLess(agreement(data.y, theirs).rand, 0.6)

    def test_a_component_can_collapse_and_the_ridge_stops_it(self) -> None:
        """One component on a single sample has a variance of 0, and its likelihood has no limit. Without the ridge the
        fit says what happened; with it, the covariance stops at the ridge."""
        X = np.vstack([socks(30).X, [[50.0, 50.0]]])
        groups = np.eye(2)[(X[:, 0] > 40).astype(int)]
        start = maximisation(X, groups, "full", 1.0)
        with self.assertRaisesRegex(ValueError, "collapsed"):
            em(X, start, "full")
        fit = em(X, start, "full", ridge=1e-3)
        np.testing.assert_allclose(
            fit.mixture.covariances[1], 1e-3 * np.eye(2), atol=1e-9
        )

    def test_the_bic_counts_the_free_numbers(self) -> None:
        """Three components of two features: 2 weights, 6 means and 9, 6 or 3 numbers of covariance. With ln p = -10 and
        100 samples, the full one costs 20 + 17 ln 100."""
        self.assertEqual([parameter_count(3, 2, s) for s in SHAPES], [17, 14, 11])
        self.assertAlmostEqual(bic(-10.0, 100, 3, 2, "full"), 20 + 17 * log(100))

    def test_what_is_refused(self) -> None:
        """No components, an unknown shape, more components than samples and a component without samples."""
        for options in ({"k": 0}, {"restarts": 0}, {"shape": "pear"}):
            with self.assertRaises(ValueError):
                GaussianMixture(**options)
        with self.assertRaisesRegex(ValueError, "cannot be learned"):
            GaussianMixture(4).fit(np.zeros((3, 2)))
        with self.assertRaisesRegex(ValueError, "lost all its samples"):
            maximisation(np.zeros((3, 1)), np.eye(2)[[0, 0, 0]])


class Relatives(unittest.TestCase):
    def test_k_means_is_the_limit_of_small_spheres(self) -> None:
        """With equal weights and a tiny variance everywhere, the responsibilities are the assignments of k-means, and
        the means of the M step are the next centres, all along a descent."""
        X = socks(150).X
        run = lloyd(X, random_centres(X, 3, np.random.default_rng(5)))
        for now, after in zip(run.path, run.path[1:], strict=False):
            soft = expectation(equal_spheres(now, 1e-6), X)[0]
            np.testing.assert_allclose(soft, hard(X, now), atol=1e-6)
            np.testing.assert_allclose(maximisation(X, soft).means, after, atol=1e-5)

    def test_forward_backward_gives_the_responsibilities(self) -> None:
        """A hidden Markov model whose transitions do not depend on the state has the posteriors and the likelihood of
        the mixture, and its expected moves are the sums of products of neighbouring responsibilities."""
        for seed in range(5):
            X = socks(120, seed).X
            mixture = GaussianMixture(3, restarts=1, seed=seed).fit(X).mixture_
            responsibilities, log_likelihood = expectation(mixture, X)
            read = forward_backward(mixture, X)
            np.testing.assert_allclose(
                read.responsibilities, responsibilities, atol=1e-10
            )
            self.assertAlmostEqual(read.log_likelihood, log_likelihood, places=7)
            np.testing.assert_allclose(
                read.moves, responsibilities[:-1].T @ responsibilities[1:], atol=1e-8
            )


if __name__ == "__main__":
    unittest.main()
