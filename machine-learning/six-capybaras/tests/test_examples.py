"""The examples against arithmetic done by hand, in fractions where there are some."""

import math
import unittest
from fractions import Fraction

import numpy as np
from sklearn.linear_model import Lasso, Ridge

from capybaras import supervised, unsupervised
from capybaras.data import COUNTS, NAP, SLICES, SUN, TABLE, X


class Supervised(unittest.TestCase):
    def test_the_line_is_the_one_of_the_formula(self) -> None:
        """S_xy = S_xx = 17.5, so the slope is 1 and the intercept 4.5 - 3.5."""
        sun = SUN - SUN.mean()
        self.assertEqual((sun @ SLICES, sun @ sun), (17.5, 17.5))
        np.testing.assert_allclose(supervised.line(), [1, 1], atol=1e-12)

    def test_the_errors_of_the_line(self) -> None:
        """The residuals are -1, 1, 1, -1, 0, 0, and the total sum of squares is 21.5."""
        scores = supervised.regression_scores()
        self.assertAlmostEqual(scores["MSE"], 4 / 6)
        self.assertAlmostEqual(scores["MAE"], 4 / 6)
        self.assertAlmostEqual(scores["RMSE"], math.sqrt(4 / 6))
        self.assertAlmostEqual(scores["R2"], 1 - 4 / 21.5)

    def test_the_polynomial_of_degree_5_is_the_extrapolation_of_differences(
        self,
    ) -> None:
        """Through six points the table of differences gives 36 slices at 7 hours, and -13 without sun."""
        table = [list(map(int, SLICES))]
        while len(table[-1]) > 1:
            table.append(
                [b - a for a, b in zip(table[-1], table[-1][1:], strict=False)]
            )
        after = before = 0
        for row in reversed(table):
            after, before = row[-1] + after, row[0] - before
        self.assertEqual((before, after), (-13, 36))
        last = supervised.degrees()[-1]
        np.testing.assert_allclose([last.at_zero, last.at_seven], [-13, 36], atol=1e-9)

    def test_the_penalties_follow_their_formulas_and_scikit_learn(self) -> None:
        ridges, lassos, limit = supervised.shrinkage()
        for alpha, slope in ridges:
            self.assertAlmostEqual(slope, 17.5 / (17.5 + alpha))
            if alpha:
                self.assertAlmostEqual(
                    slope, Ridge(alpha=alpha).fit(X, SLICES).coef_[0]
                )
        for alpha, slope in lassos:
            self.assertAlmostEqual(slope, max(17.5 / 6 - alpha, 0) / (17.5 / 6))
            self.assertAlmostEqual(
                slope, Lasso(alpha=alpha, tol=1e-12).fit(X, SLICES).coef_[0]
            )
        self.assertAlmostEqual(limit, 17.5 / 6)

    def test_ridge_is_the_most_probable_slope_under_a_normal_prior(self) -> None:
        """With noise variance 2 and prior variance 0.4, alpha is 5: no other slope has a higher posterior."""
        slope = dict(supervised.shrinkage()[0])[5]

        def posterior(w: float) -> float:
            b = SLICES.mean() - w * SUN.mean()
            return -np.sum((w * SUN + b - SLICES) ** 2) / (2 * 2) - w * w / (2 * 0.4)

        for step in (-1e-3, 1e-3):
            self.assertGreater(posterior(slope), posterior(slope + step))

    def test_the_mean_and_the_median_minimise_their_losses(self) -> None:
        """With 70 slices for Farofa the mean moves to 15, and the median stays at 4.5."""
        slices = np.append(SLICES[:5], 70)
        self.assertEqual((slices.mean(), np.median(slices)), (15, 4.5))
        c = np.linspace(0, 20, 2001)[:, None]
        self.assertAlmostEqual(c[np.argmin(np.sum((slices - c) ** 2, axis=1))][0], 15)
        best = np.sum(np.abs(slices - c), axis=1)
        self.assertAlmostEqual(best.min(), np.sum(np.abs(slices - 4.5)))

    def test_the_losses(self) -> None:
        for margin, mistake, hinge, log_loss in supervised.losses():
            self.assertEqual(mistake, 1 if margin <= 0 else 0)
            self.assertEqual(hinge, max(0, 1 - margin))
            self.assertAlmostEqual(log_loss, math.log(1 + math.exp(-margin)))

    def test_the_gains_of_the_tree_in_fractions(self) -> None:
        def gini(group) -> Fraction:
            return 1 - sum(
                Fraction(int(np.sum(group == c)), len(group)) ** 2 for c in (0, 1)
            )

        for threshold, gain, _ in supervised.cuts():
            left, right = NAP[SUN <= threshold], NAP[SUN > threshold]
            exact = (
                gini(NAP)
                - Fraction(len(left), 6) * gini(left)
                - Fraction(len(right), 6) * gini(right)
            )
            self.assertAlmostEqual(gain, float(exact))
        self.assertAlmostEqual(supervised.cuts()[2][1], 2 / 9)

    def test_naive_bayes_by_hand_for_dalva(self) -> None:
        def normal(x: float, mean: float, variance: float) -> float:
            return math.exp(-((x - mean) ** 2) / (2 * variance)) / math.sqrt(
                2 * math.pi * variance
            )

        asleep, awake = normal(4, 5, 1) / 3, normal(4, 2.75, 2.1875) * 2 / 3
        self.assertAlmostEqual(
            supervised.naive_bayes()[2][3], asleep / (asleep + awake), places=6
        )

    def test_logistic_regression_leaves_no_gradient(self) -> None:
        """At the minimum the residuals p - y add up to zero, also when weighted by the sun."""
        residual = supervised.probabilities() - NAP
        self.assertAlmostEqual(residual.sum(), 0, places=6)
        self.assertAlmostEqual(residual @ SUN, 0, places=6)

    def test_the_area_counts_the_pairs_in_order(self) -> None:
        p = supervised.probabilities()
        pairs = [p[i] > p[j] for i in range(6) for j in range(6) if NAP[i] > NAP[j]]
        self.assertEqual((sum(pairs), len(pairs)), (7, 8))
        self.assertEqual(supervised.area(), 7 / 8)

    def test_the_threshold_of_the_costs(self) -> None:
        """With costs of 3 and 1, the cheapest threshold is 1/4: no other one costs less on average."""

        def cost(threshold: float, p: np.ndarray) -> float:
            return float(np.where(p >= threshold, 1 - p, 3 * p).sum())

        p = np.linspace(0, 1, 1001)
        best = cost(0.25, p)
        for other in (0.1, 0.2, 0.3, 0.5):
            self.assertGreater(cost(other, p), best)

    def test_the_first_round_of_boosting_by_hand(self) -> None:
        """The means of the errors on the two sides of 3.5 are -5.5/3 and 5.5/3."""
        errors = SLICES - 4.5
        left = errors - np.repeat([-5.5 / 3, 5.5 / 3], 3)
        rounds = supervised.boosting()
        np.testing.assert_allclose(rounds[:2], [21.5, left @ left])


class Unsupervised(unittest.TestCase):
    def test_kmeans_by_hand(self) -> None:
        """Amora and Bento as centres: 84 + 2 at first, and 2 + 2/3 for each group at the end, plus 2/3."""
        run = unsupervised.groups()
        np.testing.assert_allclose(run.history, [86, 11.25, 16 / 3])
        order = np.argsort(run.centres[:, 0])
        np.testing.assert_allclose(run.centres[order], [[2, 8 / 3], [5, 19 / 3]])

    def test_the_shares_are_bayes_rule(self) -> None:
        """Cacau is at 10/9 and 136/9 of the two centres, so the share is 1 / (1 + e^-1.75)."""
        centres = unsupervised.groups().centres
        near = int(np.argmin(centres[:, 0]))
        share = unsupervised.soft_groups()[2, near]
        self.assertAlmostEqual(share, 1 / (1 + math.exp(-(136 / 9 - 10 / 9) / 8)))

    def test_the_rand_index_by_pairs(self) -> None:
        table, rand = unsupervised.naps_and_groups()
        np.testing.assert_array_equal(table, [[3, 1], [0, 2]])
        self.assertAlmostEqual(rand, (4 - 2.8) / (6.5 - 2.8))

    def test_the_components_solve_the_quadratic(self) -> None:
        """The eigenvalues of [[3.5, 3.5], [3.5, 4.3]] add up to 7.8 and multiply to 2.8."""
        np.testing.assert_allclose(np.cov(TABLE.T), [[3.5, 3.5], [3.5, 4.3]])
        pca = unsupervised.components()
        self.assertAlmostEqual(pca.variance_.sum(), 7.8)
        self.assertAlmostEqual(pca.variance_.prod(), 2.8)
        down, between, up = unsupervised.slopes()
        self.assertTrue(down < between < up)

    def test_no_product_of_rank_2_beats_the_svd(self) -> None:
        """Eckart and Young: what the SVD leaves is the least; NMF is close, and k-means farther."""
        values, _ = unsupervised.latent_semantics()
        least = float(np.sum(values[2:] ** 2))
        left = unsupervised.nmf()[2]
        self.assertGreaterEqual(left, least - 1e-9)
        self.assertLess(left, unsupervised.letters_by_kmeans()[1])
        self.assertEqual(np.sum(COUNTS**2), 28)

    def test_the_multiplicative_updates_never_raise_the_error(self) -> None:
        """The two updates of the note, from a random start, go down to the error that scikit-learn finds."""
        rng = np.random.default_rng(1)
        x, z, w = COUNTS.astype(float), rng.random((6, 2)), rng.random((2, 5))
        errors = []
        for _ in range(3000):
            w *= (z.T @ x) / (z.T @ z @ w)
            z *= (x @ w.T) / (z @ w @ w.T)
            errors.append(float(np.sum((x - z @ w) ** 2)))
        self.assertTrue(np.all(np.diff(errors) <= 1e-12))
        self.assertAlmostEqual(errors[-1], unsupervised.nmf()[2], places=3)

    def test_the_topics_do_not_depend_on_the_seed(self) -> None:
        for seed in range(1, 4):
            for first, other in zip(
                unsupervised.lda(), unsupervised.lda(seed), strict=True
            ):
                np.testing.assert_allclose(first, other, atol=1e-3)

    def test_one_step_of_gibbs_in_fractions(self) -> None:
        half = Fraction(1, 2)
        dogs = half * (3 + half) / (13 + 5 * half)
        trees = (3 + half) * (1 + half) / (8 + 5 * half)
        exact = [float(v / (dogs + trees)) for v in (dogs, trees)]
        np.testing.assert_allclose(unsupervised.gibbs_weights(), exact)

    def test_the_gibbs_weights_are_the_posterior(self) -> None:
        """Integrating theta and phi out leaves products of gamma functions; their ratio is the weight of the note."""

        def joint(topic: int) -> float:
            words = np.array([[5, 5, 3, 0, 0], [0, 0, 1, 4, 3]], dtype=float)
            letters = np.array([[4, 0], [3, 0], [4, 0], [0, 3], [0, 3], [2, 2]], float)
            words[topic, 2] += 1
            letters[3, topic] += 1
            total = 0.0
            for rows in (words, letters):
                for row in rows:
                    total += sum(math.lgamma(v + 0.5) for v in row)
                    total -= math.lgamma(row.sum() + 0.5 * len(row))
            return total

        ratio = math.exp(joint(1) - joint(0))
        dogs, trees = unsupervised.gibbs_weights()
        self.assertAlmostEqual(trees / dogs, ratio)

    def test_the_coherence_by_hand(self) -> None:
        self.assertAlmostEqual(
            unsupervised.coherence(("tail", "walk", "bark")), math.log(5 / 4)
        )
        self.assertAlmostEqual(
            unsupervised.coherence(("tail", "leaf", "bark")), math.log(2 / 4)
        )


if __name__ == "__main__":
    unittest.main()
