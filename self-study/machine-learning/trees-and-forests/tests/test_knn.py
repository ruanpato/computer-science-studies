"""Distances and the vote of the nearest neighbours, by hand and by their properties."""

import unittest

import numpy as np

from trees.distances import pairwise
from trees.knn import KNearestNeighbours


class Distances(unittest.TestCase):
    def test_the_distances_from_the_gate_to_the_hat_by_hand(self) -> None:
        """Three metres east and four north: 5 in a straight line, 7 along the streets, 4 for a chess king, and
        the cube root of 27 + 64 for p = 3."""
        gate, hat = np.array([[1.0, 1.0]]), np.array([[4.0, 5.0]])
        for metric, distance in (
            ("euclidean", 5.0),
            ("manhattan", 7.0),
            ("chebyshev", 4.0),
            ("minkowski", 91 ** (1 / 3)),
        ):
            self.assertAlmostEqual(pairwise(gate, hat, metric)[0, 0], distance)

    def test_minkowski_contains_the_other_three(self) -> None:
        """p = 1 is manhattan, p = 2 is euclidean, and a large p is close to chebyshev."""
        rng = np.random.default_rng(1)
        A, B = rng.normal(size=(20, 4)), rng.normal(size=(30, 4))
        for p, metric, tolerance in (
            (1, "manhattan", 1e-12),
            (2, "euclidean", 1e-12),
            (200, "chebyshev", 0.02),
        ):
            np.testing.assert_allclose(
                pairwise(A, B, "minkowski", p), pairwise(A, B, metric), rtol=tolerance
            )

    def test_every_distance_is_a_metric(self) -> None:
        """Zero from a point to itself, the same both ways, and no shortcut through a third point."""
        P = np.random.default_rng(2).normal(size=(25, 3))
        for metric in ("euclidean", "manhattan", "chebyshev", "minkowski"):
            D = pairwise(P, P, metric)
            np.testing.assert_array_equal(np.diag(D), 0.0)
            np.testing.assert_allclose(D, D.T)
            through = np.min(D[:, :, np.newaxis] + D[np.newaxis, :, :], axis=1)
            self.assertTrue(np.all(D <= through + 1e-12))

    def test_what_is_refused(self) -> None:
        """p below 1, an unknown name and points of different dimensions are errors with a message."""
        a = np.zeros((1, 2))
        with self.assertRaisesRegex(ValueError, "triangle inequality"):
            pairwise(a, a, "minkowski", 0.5)
        with self.assertRaisesRegex(ValueError, "must be one of"):
            pairwise(a, a, "as the crow flies")
        with self.assertRaisesRegex(ValueError, "2 and 3 features"):
            pairwise(a, np.zeros((1, 3)))


class Neighbours(unittest.TestCase):
    def setUp(self) -> None:
        self.X = np.array([[0.0], [1.0], [3.0], [7.0], [8.0]])
        self.y = np.array(["ignored", "eaten", "eaten", "ignored", "ignored"])

    def test_a_vote_by_hand(self) -> None:
        """At 2.4 the three nearest hats are at 3, 1 and 0, with distances 0.6, 1.4 and 2.4: eaten by 2 to 1."""
        model = KNearestNeighbours(3).fit(self.X, self.y)
        distances, indices = model.neighbours(np.array([[2.4]]))
        self.assertEqual(indices.tolist(), [[2, 1, 0]])
        np.testing.assert_allclose(distances, [[0.6, 1.4, 2.4]])
        self.assertEqual(model.classes_.tolist(), ["eaten", "ignored"])
        np.testing.assert_allclose(model.predict_proba([[2.4]]), [[2 / 3, 1 / 3]])
        self.assertEqual(model.predict([[2.4]]).tolist(), ["eaten"])

    def test_votes_by_distance_by_hand(self) -> None:
        """At 0.1 with k = 3 the equal votes say eaten, 2 to 1. By distance, the hat at 0 has 10 votes and the
        hats at 1 and 3 have 1/0.9 + 1/2.9 = 1.456 together: ignored."""
        for weights, answer in (("uniform", "eaten"), ("distance", "ignored")):
            model = KNearestNeighbours(3, weights=weights).fit(self.X, self.y)
            self.assertEqual(model.predict([[0.1]]).tolist(), [answer])
        share = 10 / (10 + 1 / 0.9 + 1 / 2.9)
        self.assertAlmostEqual(model.predict_proba([[0.1]])[0, 1], share)

    def test_a_neighbour_at_distance_zero_silences_the_others(self) -> None:
        """With votes by distance, each training hat is told its own fate, however large k is."""
        model = KNearestNeighbours(5, weights="distance").fit(self.X, self.y)
        np.testing.assert_array_equal(model.predict(self.X), self.y)
        self.assertEqual(model.predict_proba([[3.0]]).tolist(), [[1.0, 0.0]])

    def test_the_ends_of_k(self) -> None:
        """k = 1 memorises the training set; k = n always answers its majority class."""
        np.testing.assert_array_equal(
            KNearestNeighbours(1).fit(self.X, self.y).predict(self.X), self.y
        )
        far = np.array([[-100.0], [2.0], [100.0]])
        self.assertEqual(
            KNearestNeighbours(5).fit(self.X, self.y).predict(far).tolist(),
            ["ignored"] * 3,
        )

    def test_a_tie_of_votes_goes_to_the_first_class(self) -> None:
        """Between one eaten and one ignored hat the answer is eaten, which comes first in the alphabet."""
        model = KNearestNeighbours(2).fit(self.X, self.y)
        self.assertEqual(model.predict([[0.5]]).tolist(), ["eaten"])

    def test_the_size_of_the_blocks_changes_nothing(self) -> None:
        """Distances computed seven new samples at a time are the ones computed all at once."""
        from unittest import mock

        rng = np.random.default_rng(3)
        X, new = rng.normal(size=(50, 3)), rng.normal(size=(40, 3))
        model = KNearestNeighbours(4).fit(X, rng.integers(0, 3, 50))
        whole = model.neighbours(new)
        with mock.patch("trees.knn.BLOCK", 7 * X.size):
            parts = model.neighbours(new)
        for a, b in zip(whole, parts, strict=True):
            np.testing.assert_array_equal(a, b)

    def test_what_is_refused(self) -> None:
        """k below 1 or above the training set, an unknown metric and unknown weights."""
        for options in ({"k": 0}, {"metric": "leagues"}, {"weights": "shouting"}):
            with self.assertRaises(ValueError):
                KNearestNeighbours(**options)
        with self.assertRaisesRegex(ValueError, "among 5 training samples"):
            KNearestNeighbours(6).fit(self.X, self.y)


if __name__ == "__main__":
    unittest.main()
