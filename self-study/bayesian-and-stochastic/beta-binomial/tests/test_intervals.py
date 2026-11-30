"""Credible and confidence intervals, checked by the properties that define them."""

import unittest
from math import sqrt

from beta_binomial.beta import Beta, update
from beta_binomial.intervals import (
    clopper_pearson,
    equal_tailed,
    highest_density,
    wald,
    wilson,
    z_value,
)
from beta_binomial.special import binomial_pmf

Z95 = 1.959963984540054


class Credible(unittest.TestCase):
    def test_the_equal_tailed_interval_leaves_the_same_mass_on_each_side(self) -> None:
        posterior = Beta(17, 13)
        interval = equal_tailed(posterior, 0.9)
        self.assertAlmostEqual(posterior.cdf(interval.lower), 0.05, delta=1e-12)
        self.assertAlmostEqual(1 - posterior.cdf(interval.upper), 0.05, delta=1e-12)

    def test_the_highest_density_interval_is_the_shortest_with_its_mass(self) -> None:
        for posterior in (Beta(17, 13), Beta(2, 9), Beta(30, 3)):
            hdi = highest_density(posterior, 0.95)
            tails = equal_tailed(posterior, 0.95)
            self.assertAlmostEqual(
                posterior.cdf(hdi.upper) - posterior.cdf(hdi.lower), 0.95, delta=1e-10
            )
            self.assertAlmostEqual(
                posterior.pdf(hdi.lower), posterior.pdf(hdi.upper), delta=1e-5
            )
            self.assertLessEqual(hdi.width, tails.width + 1e-12)

    def test_a_symmetric_posterior_has_the_same_two_intervals(self) -> None:
        hdi = highest_density(Beta(5, 5))
        tails = equal_tailed(Beta(5, 5))
        self.assertAlmostEqual(hdi.lower, tails.lower, delta=1e-8)
        self.assertAlmostEqual(hdi.upper, tails.upper, delta=1e-8)

    def test_a_falling_density_starts_its_highest_density_interval_at_zero(
        self,
    ) -> None:
        hdi = highest_density(update(Beta(1, 1), 0, 5))
        self.assertEqual(hdi.lower, 0.0)
        self.assertAlmostEqual(hdi.upper, 1 - 0.05 ** (1 / 6), delta=1e-8)

    def test_a_u_shaped_density_has_no_single_highest_density_interval(self) -> None:
        with self.assertRaises(ValueError):
            highest_density(Beta(0.5, 0.5))


class Confidence(unittest.TestCase):
    def test_z_of_the_usual_levels(self) -> None:
        self.assertAlmostEqual(z_value(0.95), Z95, delta=1e-12)
        self.assertAlmostEqual(z_value(0.9), 1.6448536269514722, delta=1e-12)
        with self.assertRaises(ValueError):
            z_value(1.0)

    def test_wald_is_the_estimate_plus_or_minus_z_standard_errors(self) -> None:
        interval = wald(13, 20)
        half = Z95 * sqrt(0.65 * 0.35 / 20)
        self.assertAlmostEqual(interval.lower, 0.65 - half, delta=1e-12)
        self.assertAlmostEqual(interval.upper, 0.65 + half, delta=1e-12)
        self.assertEqual(wald(0, 5).width, 0.0)

    def test_the_wilson_ends_solve_the_score_equation(self) -> None:
        """|p̂ - p| = z sqrt(p (1 - p) / n) at both ends of the Wilson interval."""
        for x, n in ((13, 20), (1, 10), (49, 50)):
            interval = wilson(x, n)
            for p in (interval.lower, interval.upper):
                self.assertAlmostEqual(
                    abs(x / n - p), Z95 * sqrt(p * (1 - p) / n), delta=1e-12
                )

    def test_the_clopper_pearson_ends_leave_half_of_alpha_in_each_binomial_tail(
        self,
    ) -> None:
        """P(X >= x | lower) = 0.025 and P(X <= x | upper) = 0.025, summed over the binomial itself."""
        for x, n in ((13, 20), (1, 10), (4, 5)):
            interval = clopper_pearson(x, n)
            upper_tail = sum(
                binomial_pmf(n, k, interval.lower) for k in range(x, n + 1)
            )
            lower_tail = sum(binomial_pmf(n, k, interval.upper) for k in range(x + 1))
            self.assertAlmostEqual(upper_tail, 0.025, delta=1e-10)
            self.assertAlmostEqual(lower_tail, 0.025, delta=1e-10)

    def test_clopper_pearson_with_no_success_has_a_closed_form(self) -> None:
        interval = clopper_pearson(0, 5)
        self.assertEqual(interval.lower, 0.0)
        self.assertAlmostEqual(interval.upper, 1 - 0.025 ** (1 / 5), delta=1e-12)
        self.assertEqual(clopper_pearson(5, 5).upper, 1.0)

    def test_impossible_data_are_refused(self) -> None:
        for method in (wald, wilson, clopper_pearson):
            with self.assertRaises(ValueError):
                method(3, 2)
            with self.assertRaises(ValueError):
                method(0, 0)


if __name__ == "__main__":
    unittest.main()
