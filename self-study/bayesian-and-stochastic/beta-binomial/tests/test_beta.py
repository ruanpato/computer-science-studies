"""The Beta distribution, the conjugate update and the posterior predictive, against closed forms."""

import unittest
from math import log

from beta_binomial.beta import (
    Beta,
    log_marginal_likelihood,
    predictive,
    predictive_mean,
    predictive_pmf,
    predictive_variance,
    update,
)


class Update(unittest.TestCase):
    def test_the_posterior_adds_successes_to_a_and_failures_to_b(self) -> None:
        self.assertEqual(update(Beta(4, 6), 13, 20), Beta(17, 13))
        self.assertEqual(update(Beta(0.5, 0.5), 0, 5), Beta(0.5, 5.5))
        self.assertEqual(
            update(update(Beta(1, 1), 3, 4), 10, 16), update(Beta(1, 1), 13, 20)
        )

    def test_impossible_data_and_parameters_are_refused(self) -> None:
        with self.assertRaises(ValueError):
            update(Beta(1, 1), 6, 5)
        with self.assertRaises(ValueError):
            Beta(0, 1)

    def test_mean_variance_and_mode(self) -> None:
        beta = Beta(17, 13)
        self.assertAlmostEqual(beta.mean, 17 / 30)
        self.assertAlmostEqual(beta.variance, 17 * 13 / (30**2 * 31))
        self.assertAlmostEqual(beta.mode, 16 / 28)
        self.assertEqual(Beta(1, 6).mode, 0.0)
        self.assertEqual(Beta(3, 0.5).mode, 1.0)
        self.assertIsNone(Beta(1, 1).mode)
        self.assertIsNone(Beta(0.5, 0.5).mode)

    def test_the_density_integrates_to_one(self) -> None:
        for beta in (Beta(17, 13), Beta(2, 9), Beta(1, 1)):
            steps = 2000
            h = 1 / steps
            simpson = sum(
                (1 if i in (0, steps) else 4 if i % 2 else 2) * beta.pdf(i * h)
                for i in range(steps + 1)
            )
            self.assertAlmostEqual(simpson * h / 3, 1.0, delta=1e-9)

    def test_beta_one_b_has_closed_form_cdf_and_quantiles(self) -> None:
        beta = Beta(1, 6)
        for x in (0.01, 0.2, 0.7):
            self.assertAlmostEqual(beta.cdf(x), 1 - (1 - x) ** 6, delta=1e-14)
        for q in (0.025, 0.5, 0.975):
            self.assertAlmostEqual(beta.ppf(q), 1 - (1 - q) ** (1 / 6), delta=1e-13)


class Predictive(unittest.TestCase):
    def test_a_uniform_prior_predicts_every_count_equally(self) -> None:
        for future in (1, 4, 10):
            for value in predictive(Beta(1, 1), future):
                self.assertAlmostEqual(value, 1 / (future + 1), delta=1e-14)

    def test_one_more_trial_succeeds_with_the_posterior_mean(self) -> None:
        """Laplace's rule of succession: (x + 1) / (n + 2) after x of n with a uniform prior."""
        self.assertAlmostEqual(
            predictive_pmf(update(Beta(1, 1), 30, 30), 1, 1), 31 / 32, delta=1e-14
        )
        self.assertAlmostEqual(predictive_pmf(Beta(17, 13), 1, 1), 17 / 30, delta=1e-14)

    def test_sums_mean_and_variance_agree_with_the_formulas(self) -> None:
        posterior = Beta(17, 13)
        for future in (1, 5, 40):
            pmf = predictive(posterior, future)
            mean = sum(k * value for k, value in enumerate(pmf))
            second = sum(k * k * value for k, value in enumerate(pmf))
            self.assertAlmostEqual(sum(pmf), 1.0, delta=1e-12)
            self.assertAlmostEqual(
                mean, predictive_mean(posterior, future), delta=1e-10
            )
            self.assertAlmostEqual(
                second - mean**2, predictive_variance(posterior, future), delta=1e-9
            )

    def test_with_a_uniform_prior_every_count_of_successes_is_equally_likely_beforehand(
        self,
    ) -> None:
        """The evidence P(x | n) = 1 / (n + 1) for every x when the prior is Beta(1, 1)."""
        for x in range(21):
            self.assertAlmostEqual(
                log_marginal_likelihood(Beta(1, 1), x, 20), -log(21), delta=1e-12
            )


if __name__ == "__main__":
    unittest.main()
