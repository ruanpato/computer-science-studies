"""P(B > A), the expected losses and the difference, each one by more than one road."""

import math
import unittest
from fractions import Fraction

import numpy as np

import abtest  # noqa: F401  (puts the neighbouring works on the path)
from abtest import posterior
from abtest.counts import CASES, Counts, read_counts
from beta_binomial.beta import Beta
from markov.compare import LIMIT

PAIRS = [
    (Beta(1, 1), Beta(1, 1)),
    (Beta(25, 177), Beta(37, 165)),
    (Beta(2, 8), Beta(6, 5)),
    (Beta(91, 911), Beta(55, 947)),
    (Beta(1, 6), Beta(6, 1)),
    (Beta(3, 40), Beta(300, 4000)),
]
# Parameters that are not whole, below 1, or very unlike each other.
ODD = [
    (Beta(0.5, 0.5), Beta(0.5, 0.5)),
    (Beta(0.1, 0.3), Beta(0.2, 0.1)),
    (Beta(24.5, 176.5), Beta(36.5, 164.5)),
    (Beta(0.5, 0.5), Beta(1200, 8800)),
    (Beta(1200.5, 8800), Beta(1, 1)),
]


class Posterior(unittest.TestCase):
    def test_a_posterior_is_the_prior_plus_the_counts(self) -> None:
        """24 yes of 200 turn Beta(1, 1) into Beta(25, 177)."""
        self.assertEqual(Counts(24, 200).posterior(), Beta(25, 177))
        self.assertEqual(Counts(24, 200).posterior(Beta(6, 44)), Beta(30, 220))

    def test_a_small_case_by_hand(self) -> None:
        """One yes for B and one no for A, from the uniform prior: P(B > A) = 5/6, and the losses are 11/30 and 1/30."""
        self.assertEqual(posterior.as_fraction(Beta(1, 2), Beta(2, 1)), Fraction(5, 6))
        self.assertAlmostEqual(
            posterior.by_quadrature(Beta(1, 2), Beta(2, 1)), 5 / 6, 13
        )
        losses = posterior.expected_losses(Beta(1, 2), Beta(2, 1))
        self.assertAlmostEqual(losses[0], 11 / 30, 13)
        self.assertAlmostEqual(losses[1], 1 / 30, 13)

    def test_three_roads_without_draws(self) -> None:
        """The quadrature and the sum of floats agree with the sum of exact fractions to ten decimals."""
        for A, B in PAIRS:
            exact = float(posterior.as_fraction(A, B))
            self.assertAlmostEqual(posterior.by_quadrature(A, B), exact, 10)
            self.assertAlmostEqual(posterior.by_sum(A, B), exact, 10)

    def test_the_draws_agree_with_the_quadrature(self) -> None:
        """The share of 200,000 pairs of draws is within 4.5 standard errors of the integral, for every pair."""
        for seed, (A, B) in enumerate(PAIRS + ODD):
            rng = np.random.default_rng(seed)
            exact = posterior.by_quadrature(A, B)
            drawn = posterior.by_draws(A, B, 200_000, rng)
            error = math.sqrt(exact * (1 - exact) / 200_000)
            self.assertLessEqual(abs(drawn.value - exact), LIMIT * error, (A, B))

    def test_somebody_is_better(self) -> None:
        """P(B > A) + P(A > B) = 1, whichever of the two is the narrower."""
        for A, B in PAIRS + ODD:
            both = posterior.by_quadrature(A, B) + posterior.by_quadrature(B, A)
            self.assertAlmostEqual(both, 1, 9, (A, B))

    def test_the_sum_needs_whole_parameters(self) -> None:
        """Half a success has no term in the sum, and the message names the other road."""
        with self.assertRaisesRegex(ValueError, "use the quadrature"):
            posterior.by_sum(Beta(1, 1), Beta(1.5, 1))


class Loss(unittest.TestCase):
    def test_closed_form_and_quadrature(self) -> None:
        """The formula of the expected loss and the integral of max(B - A, 0) agree."""
        for A, B in PAIRS + ODD:
            closed = posterior.expected_losses(A, B)
            summed = posterior.losses_by_quadrature(A, B)
            for one, other in zip(closed, summed, strict=True):
                self.assertAlmostEqual(one, other, 9, (A, B))

    def test_draws(self) -> None:
        """So does the mean of 200,000 draws, within 4.5 standard errors."""
        for seed, (A, B) in enumerate(PAIRS[:4] + ODD[:3]):
            rng = np.random.default_rng(100 + seed)
            closed = posterior.expected_losses(A, B)
            drawn = posterior.loss_by_draws(A, B, 200_000, rng)
            for one, other in zip(closed, drawn, strict=True):
                self.assertLessEqual(
                    abs(one - other.value), LIMIT * other.error, (A, B)
                )

    def test_the_losses_differ_by_the_difference_of_the_means(self) -> None:
        """E[max(D, 0)] - E[max(-D, 0)] = E[D], and neither loss is negative."""
        for A, B in PAIRS + ODD:
            loss_a, loss_b = posterior.expected_losses(A, B)
            self.assertAlmostEqual(loss_a - loss_b, B.mean - A.mean, 9)
            self.assertGreaterEqual(min(loss_a, loss_b), 0)

    def test_two_uniform_rates(self) -> None:
        """With nothing seen, either choice loses 1/6 on average: the mean of max(B - A, 0) for two uniforms."""
        for loss in posterior.expected_losses(Beta(1, 1), Beta(1, 1)):
            self.assertAlmostEqual(loss, 1 / 6, 12)


class DifferenceOfRates(unittest.TestCase):
    def test_the_density_has_area_one_and_the_right_mean(self) -> None:
        """The density of B - A adds up to 1, with the mean and the variance of the two posteriors."""
        for A, B in PAIRS[1:4]:
            gap = posterior.Difference(A, B)
            d = np.linspace(-1, 1, 8001)
            weights = gap.pdf(d) * (d[1] - d[0])
            self.assertAlmostEqual(weights.sum(), 1, 5)
            self.assertAlmostEqual(weights @ d, gap.mean, 5)
            self.assertAlmostEqual(math.sqrt(weights @ (d - gap.mean) ** 2), gap.sd, 5)

    def test_zero_separates_the_two_variants(self) -> None:
        """P(B - A <= 0) is 1 - P(B > A)."""
        for A, B in PAIRS:
            below = posterior.Difference(A, B).cdf(0.0)
            self.assertAlmostEqual(below, 1 - posterior.by_quadrature(A, B), 9)

    def test_the_interval_holds_what_it_says(self) -> None:
        """Between the ends of the 95% interval there is 0.95, with 0.025 on each side."""
        for A, B in PAIRS:
            gap = posterior.Difference(A, B)
            low, high = gap.interval(0.95)
            self.assertAlmostEqual(gap.cdf(low), 0.025, 6)
            self.assertAlmostEqual(gap.cdf(high), 0.975, 6)


class Reading(unittest.TestCase):
    def test_counts(self) -> None:
        """24/200 is read, printed back, and refused when it makes no sense."""
        self.assertEqual(str(read_counts("24/200")), "24/200")
        self.assertEqual(read_counts("0/3").rate, 0)
        for text in ("24", "a/b", "3/2", "-1/5", "0/0", "1/2/3"):
            with self.assertRaises(ValueError, msg=text):
                read_counts(text)

    def test_the_cases_cover_the_four_situations(self) -> None:
        """Undecided, nearly equal, tiny, and clearly worse."""
        chances = {
            name: posterior.by_quadrature(*(one.posterior() for one in case.counts))
            for name, case in CASES.items()
        }
        self.assertTrue(0.95 < chances["ferry"] < 0.975)
        self.assertTrue(0.5 < chances["soup"] < 0.6)
        self.assertTrue(sum(one.shown for one in CASES["bell"].counts) < 20)
        self.assertTrue(chances["choir"] < 0.001)
