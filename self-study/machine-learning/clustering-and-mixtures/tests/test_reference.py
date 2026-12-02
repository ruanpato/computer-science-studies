"""The comparison with scikit-learn from the same starting points."""

import unittest

import numpy as np
from sklearn import metrics
from sklearn.cluster import KMeans as Reference
from sklearn.mixture import GaussianMixture as ReferenceMixture

from clusters.data import load, socks
from clusters.kmeans import KMeans, lloyd
from clusters.mixture import SHAPES, GaussianMixture, em, maximisation
from clusters.reference import compare, sklearn_em
from clusters.selection import agreement, silhouettes


class AgainstScikitLearn(unittest.TestCase):
    def test_every_row_of_the_comparison_agrees(self) -> None:
        """The 23 comparisons of the interface, on the bees, the socks and the digits, differ by less than 1e-6, and no
        sample is in another group."""
        rows = compare()
        self.assertEqual(len(rows), 23)
        for row in rows:
            self.assertLess(row.gap, 1e-6, row)

    def test_the_same_inertia_from_the_same_centres(self) -> None:
        """Over 100 random clouds of real numbers, where no sample is as far from one centre as from another, and no
        centre starts empty, since it is a sample."""
        rng = np.random.default_rng(1)
        for _ in range(100):
            n, d, k = (int(v) for v in rng.integers([20, 1, 2], [120, 5, 7]))
            X = rng.normal(size=(n, d))
            centres = X[rng.choice(n, k, replace=False)]
            ours = lloyd(X, centres)
            theirs = Reference(k, init=centres, n_init=1, tol=0.0).fit(X)
            np.testing.assert_allclose(ours.inertia, theirs.inertia_, rtol=1e-9)
            np.testing.assert_array_equal(ours.labels, theirs.labels_)

    def test_restarts_reach_what_the_reference_reaches(self) -> None:
        """With ten starts each, the best inertia of the bees is the same, and that of the digits is within half a
        percent: there the valleys are many, and the two programs draw other starts."""
        for name, k, limit in (("bees", 5, 1e-9), ("digits", 10, 5e-3)):
            X = load(name).X
            theirs = Reference(k, n_init=10, random_state=0).fit(X).inertia_
            self.assertLess(abs(KMeans(k).fit(X).inertia_ / theirs - 1), limit)

    def test_em_agrees_at_every_iteration(self) -> None:
        """For each shape, the likelihood after 1, 2, 3, 5 and 8 iterations from the same mixture."""
        X = socks(150).X
        rng = np.random.default_rng(2)
        for shape in SHAPES:
            start = maximisation(X, rng.dirichlet([1, 1, 1], len(X)), shape, 1e-6)
            ours = em(X, start, shape, 1e-6, 8, tolerance=-np.inf)
            for i in (1, 2, 3, 5, 8):
                theirs = sklearn_em(X, start, shape, 1e-6, i)
                self.assertAlmostEqual(
                    ours.history[i], theirs.score(X) * len(X), places=6
                )

    def test_the_converged_mixture_is_the_one_of_the_reference(self) -> None:
        """Left to choose its own starts, scikit-learn ends at the same likelihood of the socks."""
        X = socks().X
        ours = GaussianMixture(3).fit(X)
        theirs = ReferenceMixture(3, n_init=5, tol=1e-9, max_iter=500, random_state=0)
        self.assertAlmostEqual(
            ours.best_.log_likelihood, theirs.fit(X).score(X) * len(X), places=2
        )

    def test_silhouettes_and_rand_index_one_by_one(self) -> None:
        """The silhouette of each sample, and the index of 100 random groupings, groups of one sample included."""
        rng = np.random.default_rng(3)
        X = rng.normal(size=(60, 3))
        for _ in range(100):
            a, b = (rng.integers(0, int(rng.integers(2, 25)), 60) for _ in range(2))
            np.testing.assert_allclose(
                silhouettes(X, a), metrics.silhouette_samples(X, a), atol=1e-9
            )
            self.assertAlmostEqual(
                agreement(a, b).rand, metrics.adjusted_rand_score(a, b)
            )


if __name__ == "__main__":
    unittest.main()
