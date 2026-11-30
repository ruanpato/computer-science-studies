"""The Naive Bayes models against posteriors worked out by hand."""

import math
import unittest

import numpy as np

from classifiers.naive_bayes import GaussianNB, MultinomialNB


class Multinomial(unittest.TestCase):
    # Two words. "cat" letters: counts (3, 1) and (1, 1), so N = (4, 2); one "pie" letter: (0, 2).
    X = np.array([[3, 1], [1, 1], [0, 2]], dtype=float)
    y = np.array(["cat", "cat", "pie"])

    def test_laplace_smoothing_by_hand(self) -> None:
        model = MultinomialNB(alpha=1.0).fit(self.X, self.y)
        # theta_cat = (4 + 1, 2 + 1) / 8, theta_pie = (0 + 1, 2 + 1) / 4
        np.testing.assert_allclose(
            np.exp(model.feature_log_prob_), [[5 / 8, 3 / 8], [1 / 4, 3 / 4]]
        )
        np.testing.assert_allclose(np.exp(model.class_log_prior_), [2 / 3, 1 / 3])

    def test_posterior_of_one_cat_word_and_one_pie_word(self) -> None:
        # P(cat | x) is proportional to 2/3 * 5/8 * 3/8 = 5/32 and P(pie | x) to 1/3 * 1/4 * 3/4 = 2/32.
        model = MultinomialNB().fit(self.X, self.y)
        np.testing.assert_allclose(
            model.predict_proba(np.array([[1.0, 1.0]])), [[5 / 7, 2 / 7]]
        )
        self.assertEqual(model.predict(np.array([[1.0, 1.0]]))[0], "cat")

    def test_without_smoothing_an_unseen_word_rules_a_class_out(self) -> None:
        with np.errstate(divide="ignore"):
            model = MultinomialNB(alpha=0.0).fit(self.X, self.y)
            proba = model.predict_proba(np.array([[1.0, 0.0]]))
        np.testing.assert_allclose(proba, [[1.0, 0.0]])
        self.assertEqual(model.feature_log_prob_[1, 0], -np.inf)

    def test_negative_features_are_refused(self) -> None:
        with self.assertRaises(ValueError):
            MultinomialNB().fit(np.array([[1.0, -1.0], [0.0, 1.0]]), [0, 1])

    def test_most_informative_words(self) -> None:
        model = MultinomialNB().fit(self.X, self.y)
        top = model.most_informative_features(["whiskers", "crust"], top=1)
        self.assertEqual(top["cat"][0][0], "whiskers")
        self.assertAlmostEqual(top["cat"][0][1], math.log((5 / 8) / (1 / 4)))
        self.assertEqual(top["pie"][0][0], "crust")


class Gaussian(unittest.TestCase):
    # One feature. Class a: 1, 2, 3 (mean 2, variance 2/3); class b: 6, 8 (mean 7, variance 1).
    X = np.array([[1.0], [2.0], [3.0], [6.0], [8.0]])
    y = np.array(["a", "a", "a", "b", "b"])

    def test_means_variances_and_priors(self) -> None:
        model = GaussianNB(var_smoothing=0.0).fit(self.X, self.y)
        np.testing.assert_allclose(model.theta_, [[2.0], [7.0]])
        np.testing.assert_allclose(model.var_, [[2 / 3], [1.0]])
        np.testing.assert_allclose(np.exp(model.class_log_prior_), [3 / 5, 2 / 5])

    def test_joint_log_likelihood_at_four(self) -> None:
        model = GaussianNB(var_smoothing=0.0).fit(self.X, self.y)

        def log_normal(x: float, mean: float, var: float) -> float:
            return -0.5 * math.log(2 * math.pi * var) - (x - mean) ** 2 / (2 * var)

        expected = [
            math.log(3 / 5) + log_normal(4, 2, 2 / 3),
            math.log(2 / 5) + log_normal(4, 7, 1),
        ]
        np.testing.assert_allclose(
            model.joint_log_likelihood(np.array([[4.0]]))[0], expected
        )
        odds = expected[1] - expected[0]
        self.assertAlmostEqual(model.decision_function(np.array([[4.0]]))[0], odds)
        self.assertAlmostEqual(
            model.predict_proba(np.array([[4.0]]))[0, 1], 1 / (1 + math.exp(-odds))
        )

    def test_var_smoothing_adds_a_share_of_the_largest_variance(self) -> None:
        model = GaussianNB(var_smoothing=0.1).fit(self.X, self.y)
        epsilon = 0.1 * self.X.var()
        np.testing.assert_allclose(model.var_, [[2 / 3 + epsilon], [1.0 + epsilon]])

    def test_the_boundary_of_two_classes_with_equal_variance_is_the_midpoint(
        self,
    ) -> None:
        # Means 0 and 4, variance 1 in both classes, equal priors.
        X = np.array([[-1.0], [1.0], [3.0], [5.0]])
        model = GaussianNB(var_smoothing=0.0).fit(X, [0, 0, 1, 1])
        self.assertAlmostEqual(model.predict_proba(np.array([[2.0]]))[0, 1], 0.5)


if __name__ == "__main__":
    unittest.main()
