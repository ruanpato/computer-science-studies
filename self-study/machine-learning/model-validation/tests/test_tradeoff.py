"""The bias-variance decomposition: the theory of least squares and Ridge against the simulation."""

import unittest

import numpy as np

from validation.data import crow_times, rooster, rooster_risk, rooster_truth
from validation.models import Polynomial
from validation.tradeoff import exact, simulate, smoother

X = np.linspace(-1.0, 1.0, 25)
F = rooster_truth(X)
SIGMA = 3.0


class Decomposition(unittest.TestCase):
    def test_the_mean_by_hand(self) -> None:
        """Degree 0 predicts the mean of n targets: its bias squared is the variance of f over the times and
        its variance sigma^2 / n."""
        bias2, variance = exact(lambda: Polynomial(0), X, F, SIGMA)
        self.assertAlmostEqual(bias2, float(np.var(F)))
        self.assertAlmostEqual(variance, SIGMA**2 / 25)

    def test_the_worked_example_of_the_note(self) -> None:
        """f = 0, 2, 4 at three times with noise of variance 1: a constant costs 8/3 + 1/3 + 1 = 4, a line
        0 + 2/3 + 1 = 5/3 and a parabola 0 + 1 + 1 = 2."""
        x, f = np.array([-1.0, 0.0, 1.0]), np.array([0.0, 2.0, 4.0])
        for degree, expected in enumerate(((8 / 3, 1 / 3), (0, 2 / 3), (0, 1))):
            parts = exact(lambda d=degree: Polynomial(d), x, f, 1.0)
            np.testing.assert_allclose(parts, expected, atol=1e-12)

    def test_the_variance_of_least_squares_is_sigma2_p_over_n(self) -> None:
        """Degree d has p = d + 1 coefficients, and its smoother matrix is a projection of trace p."""
        for degree in (1, 4, 9):
            H = smoother(lambda d=degree: Polynomial(d), X)
            np.testing.assert_allclose(H @ H, H, atol=1e-8)
            self.assertAlmostEqual(float(np.trace(H)), degree + 1)
            variance = exact(lambda d=degree: Polynomial(d), X, F, SIGMA)[1]
            self.assertAlmostEqual(variance, SIGMA**2 * (degree + 1) / 25)

    def test_a_polynomial_truth_leaves_no_bias(self) -> None:
        """When f is a cubic, degree 3 and above are right on average, and degree 2 is not."""
        cubic = 1 - 2 * X + 3 * X**3
        for degree, zero in ((2, False), (3, True), (6, True)):
            bias2 = exact(lambda d=degree: Polynomial(d), X, cubic, SIGMA)[0]
            self.assertEqual(bias2 < 1e-15, zero, (degree, bias2))

    def test_the_simulation_agrees_with_the_theory(self) -> None:
        """With 2000 training sets, bias squared and variance are within 5% of sigma^2 p / n of the exact
        values, and the three parts add up to the error measured on new data within 4 standard errors."""
        for degree, alpha in ((1, 0.0), (5, 0.0), (9, 0.0), (9, 0.1)):
            with self.subTest(degree=degree, alpha=alpha):
                parts = simulate(
                    lambda d=degree, a=alpha: Polynomial(d, a), X, F, SIGMA, 2000, 8
                )
                bias2, variance = exact(
                    lambda d=degree, a=alpha: Polynomial(d, a), X, F, SIGMA
                )
                allowed = 0.05 * SIGMA**2 * (degree + 1) / 25
                self.assertLess(abs(parts.bias2 - bias2), allowed)
                self.assertLess(abs(parts.variance - variance), allowed)
                self.assertLess(abs(parts.total - parts.error), 4 * parts.error_se)

    def test_a_growing_penalty_lowers_the_variance_and_raises_the_bias(self) -> None:
        """Along Ridge's alpha, the exact variance falls and the exact bias squared rises, every step."""
        parts = np.array(
            [
                exact(lambda a=a: Polynomial(9, a), X, F, SIGMA)
                for a in np.logspace(-3, 3, 7)
            ]
        )
        self.assertTrue(np.all(np.diff(parts[:, 0]) > 0))
        self.assertTrue(np.all(np.diff(parts[:, 1]) < 0))

    def test_without_noise_only_the_bias_is_left(self) -> None:
        """Noise of 0 dB: variance 0, and the measured error is the bias squared."""
        parts = simulate(lambda: Polynomial(3), X, F, 0.0, 5)
        self.assertAlmostEqual(parts.variance, 0.0)
        self.assertAlmostEqual(parts.error, parts.bias2)

    def test_the_risk_of_the_truth_is_the_noise(self) -> None:
        """Predicting f itself costs sigma^2 = 9, and one decibel too many costs one more; the risk of a
        fitted polynomial is its mean squared error on a million new crows, within 1%."""
        self.assertAlmostEqual(rooster_risk(rooster_truth), 9.0)
        self.assertAlmostEqual(rooster_risk(lambda x: rooster_truth(x) + 1), 10.0)
        model = Polynomial(3).fit(*rooster(40, 1))
        x, y = rooster(1_000_000, 2)
        error = float(np.mean((model.predict(x) - y) ** 2))
        self.assertLess(abs(error / rooster_risk(model.predict) - 1), 0.01)

    def test_the_crows_crowd_at_both_ends(self) -> None:
        """The quarter points of the crows are 4:00, about 4:35, 6:00, about 7:25 and 8:00."""
        expected = [-1, -np.sqrt(0.5), 0, np.sqrt(0.5), 1]
        np.testing.assert_allclose(
            crow_times(np.array([0, 0.25, 0.5, 0.75, 1])), expected, atol=1e-12
        )


if __name__ == "__main__":
    unittest.main()
