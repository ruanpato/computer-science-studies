"""The primal, its subgradient, the best intercept and the certificate."""

import unittest

import numpy as np

from svm.data import load
from svm.objective import (
    best_intercept,
    certificate,
    check,
    hinge,
    primal,
    signs,
    subgradient,
)

from classifiers.gradient_check import numerical_gradient  # isort: skip


def problem(rng: np.random.Generator, n: int = 30, d: int = 3):
    X = rng.standard_normal((n, d))
    s = np.where(rng.random(n) < 0.4, -1.0, 1.0)
    s[:2] = -1.0, 1.0
    return X, s


class Subgradient(unittest.TestCase):
    def test_away_from_the_hinge_it_is_the_gradient(self) -> None:
        """At 200 random lines where no margin is within 0.001 of 1, the subgradient agrees with central differences
        in every coordinate, the intercept too."""
        rng = np.random.default_rng(1)
        seen = 0
        while seen < 200:
            X, s = problem(rng)
            point = rng.standard_normal(4)
            margins = s * (X @ point[:3] + point[3])
            if np.abs(margins - 1.0).min() < 1e-3:
                continue
            seen += 1
            w, b = subgradient(point[:3], point[3], X, s, 0.7)
            numeric = numerical_gradient(
                lambda p, X=X, s=s: primal(p[:3], p[3], X, s, 0.7), point, 1e-5
            )
            np.testing.assert_allclose(np.append(w, b), numeric, atol=1e-6)

    def test_on_the_hinge_it_still_lies_below_the_function(self) -> None:
        """At the road of the six stakes three margins are exactly 1 and there is no gradient. The plane through that
        point with the slope of the subgradient stays below P at 500 other lines, which is what the word asks."""
        data = load("six-stakes")
        _, s = signs(data.y)
        w, b = np.array([0.5, 0.5]), -2.0
        self.assertEqual(np.sum(s * (data.X @ w + b) == 1.0), 3)
        gw, gb = subgradient(w, b, data.X, s, 1.0)
        here = primal(w, b, data.X, s, 1.0)
        rng = np.random.default_rng(2)
        for _ in range(500):
            v, c = w + rng.standard_normal(2), b + rng.standard_normal()
            plane = here + gw @ (v - w) + gb * (c - b)
            self.assertLessEqual(plane, primal(v, c, data.X, s, 1.0) + 1e-12)


class Intercept(unittest.TestCase):
    def test_no_other_intercept_does_better(self) -> None:
        """On 400 random sets of scores, half of them whole numbers with many ties, the losses at the intercept are
        the least over every corner, and equal at both ends of the interval."""
        rng = np.random.default_rng(3)
        for k in range(400):
            n = int(rng.integers(2, 15))
            scores = rng.normal(0, 2, n) if k % 2 else rng.integers(-3, 4, n) * 1.0
            s = rng.choice([-1.0, 1.0], n)
            s[:2] = -1.0, 1.0

            def losses(b, scores=scores, s=s):
                return hinge(s * (scores + b)).sum()

            b, interval, _ = best_intercept(scores, s)
            least = min(losses(corner) for corner in s - scores)
            for value in (b, *interval):
                self.assertAlmostEqual(losses(value), least, places=9)
            self.assertLessEqual(interval[0], interval[1])

    def test_the_pulls_are_allowed_and_add_up_to_zero(self) -> None:
        """Below the margin 1 a sample pulls with all its strength, above it with none, and on it with a share. The
        positive pulls equal the negative ones, so the dual accepts them."""
        rng = np.random.default_rng(4)
        shared = 0
        for k in range(400):
            n = int(rng.integers(2, 15))
            scores = rng.normal(0, 2, n) if k % 2 else rng.integers(-3, 4, n) * 1.0
            s = rng.choice([-1.0, 1.0], n)
            s[:2] = -1.0, 1.0
            b, _, share = best_intercept(scores, s)
            margins = s * (scores + b)
            self.assertAlmostEqual(float(s @ share), 0.0, places=12)
            self.assertTrue(np.all((share >= 0.0) & (share <= 1.0)))
            self.assertTrue(np.all(share[margins < 1.0 - 1e-9] == 1.0))
            self.assertTrue(np.all(share[margins > 1.0 + 1e-9] == 0.0))
            shared += bool(np.any((share > 0) & (share < 1)))
        self.assertGreater(shared, 20)


class Certificates(unittest.TestCase):
    def test_the_answer_by_hand_has_no_gap(self) -> None:
        """For the six stakes with C = 1, alpha = (1/8, 1/8, 0, 1/4, 0, 0) and b = -2 give the value 1/4 in both
        problems and break no condition."""
        data = load("six-stakes")
        _, s = signs(data.y)
        K = data.X @ data.X.T
        beta = s * np.array([1 / 8, 1 / 8, 0, 1 / 4, 0, 0])
        found = certificate(K, s, 1.0, beta, -2.0)
        self.assertEqual((found.primal, found.dual, found.gap), (0.25, 0.25, 0.0))
        self.assertEqual((found.kkt, found.outside, found.balance), (0.0, 0.0, 0.0))

    def test_a_wrong_answer_is_caught(self) -> None:
        """Four wrong answers to the same stakes, and what each one breaks: the intercept moves a margin by 0.1, a
        longer w leaves a gap, a negative alpha is outside, and alphas that do not match are not balanced."""
        data = load("six-stakes")
        _, s = signs(data.y)
        K = data.X @ data.X.T
        right = s * np.array([1 / 8, 1 / 8, 0, 1 / 4, 0, 0])
        moved = certificate(K, s, 1.0, right, -1.9)
        self.assertAlmostEqual(moved.kkt, 0.1)
        self.assertGreater(moved.gap, 0.05)
        self.assertGreater(certificate(K, s, 1.0, 1.2 * right, -2.0).gap, 0.005)
        negative = s * np.array([1 / 4, 0, -1 / 8, 1 / 8, 0, 0])
        self.assertEqual(certificate(K, s, 1.0, negative, -2.0).outside, 1 / 8)
        lonely = s * np.array([0, 0, 0, 1 / 4, 0, 0])
        self.assertEqual(certificate(K, s, 1.0, lonely, -2.0).balance, 1 / 4)

    def test_no_dual_value_is_above_a_primal_one(self) -> None:
        """Weak duality: 300 random pairs of a line and of multipliers that respect the limits never cross."""
        rng = np.random.default_rng(5)
        for _ in range(300):
            X, s = problem(rng)
            C = float(rng.uniform(0.1, 3.0))
            alpha = rng.uniform(0.0, C, len(s))
            positive = s > 0
            small = min(alpha[positive].sum(), alpha[~positive].sum())
            alpha[positive] *= small / alpha[positive].sum()
            alpha[~positive] *= small / alpha[~positive].sum()
            dual = certificate(X @ X.T, s, C, s * alpha, 0.0).dual
            w = rng.standard_normal(3)
            self.assertLessEqual(dual, primal(w, rng.standard_normal(), X, s, C))


class Requests(unittest.TestCase):
    def test_two_classes_with_any_names(self) -> None:
        """The class that sorts first is -1."""
        classes, s = signs(np.array(["tomato", "goose", "tomato"]))
        self.assertEqual(classes.tolist(), ["goose", "tomato"])
        self.assertEqual(s.tolist(), [1.0, -1.0, 1.0])

    def test_one_class_or_three_are_refused(self) -> None:
        """There is no road with a single side, and no single road between three herds."""
        for y in (np.zeros(4), np.arange(3)):
            with self.assertRaisesRegex(ValueError, "separates two classes"):
                signs(y)

    def test_impossible_numbers_are_refused(self) -> None:
        """A C that is not positive, a number that is not finite, and labels that do not match the samples."""
        X, y = np.ones((2, 2)), np.array([0, 1])
        for C in (0.0, -1.0, np.inf, np.nan):
            with self.assertRaisesRegex(ValueError, "C must be a positive number"):
                check(X, y, C)
        with self.assertRaisesRegex(ValueError, "not finite"):
            check(np.array([[np.nan, 0], [0, 0]]), y, 1.0)
        with self.assertRaisesRegex(ValueError, "one row per label"):
            check(X, np.arange(3), 1.0)


if __name__ == "__main__":
    unittest.main()
