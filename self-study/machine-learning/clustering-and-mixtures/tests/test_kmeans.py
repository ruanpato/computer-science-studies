"""k-means and the criteria for the number of groups, by hand and by their properties."""

import unittest
from itertools import product

import numpy as np

from clusters.data import bees, fog
from clusters.experiments import choose, starts
from clusters.kmeans import KMeans, assign, lloyd, plus_plus
from clusters.selection import agreement, elbow, silhouette, silhouettes

SNAILS = np.array([[1.0], [2.0], [3.0], [10.0], [11.0], [12.0]])


class Descent(unittest.TestCase):
    def test_the_snails_by_hand(self) -> None:
        """From the centres 1 and 2: the first snail stays alone and the other five have the mean 7.6, then the snails
        of 1 to 3 cm go together, and the centres are 2 and 11 with an inertia of 4."""
        run = lloyd(SNAILS, np.array([[1.0], [2.0]]))
        self.assertTrue(run.converged)
        np.testing.assert_allclose(
            [c.ravel() for c in run.path[:3]], [[1, 2], [1, 7.6], [2, 11]]
        )
        # 0 + 0 + 1 + 64 + 81 + 100, then 0 + 1 + 4 + 2.4^2 + 3.4^2 + 4.4^2
        np.testing.assert_allclose(run.history[:3], [246.0, 41.68, 4.0])
        self.assertEqual(run.labels.tolist(), [0, 0, 0, 1, 1, 1])

    def test_the_inertia_never_rises(self) -> None:
        """Over 200 random clouds, sizes and starts, some with more centres than places: every iteration lowers the
        inertia or keeps it, and the last centres are the means of their groups."""
        rng = np.random.default_rng(1)
        for _ in range(200):
            n, d, k = (int(v) for v in rng.integers([6, 1, 1], [80, 5, 6]))
            X = np.round(rng.normal(size=(n, d)), int(rng.integers(0, 3)))
            run = lloyd(X, rng.normal(size=(k, d)) * 3)
            self.assertLessEqual(np.diff(run.history).max(initial=0.0), 1e-9)
            if run.converged:
                for j in np.unique(run.labels):
                    np.testing.assert_allclose(
                        run.centres[j], X[run.labels == j].mean(axis=0), atol=1e-9
                    )

    def test_an_empty_centre_moves_to_the_farthest_sample(self) -> None:
        """A centre at 100 cm has no snails. It goes to the snail at 12, the farthest from the centre at 2, and the two
        groups are found."""
        run = lloyd(SNAILS, np.array([[2.0], [100.0]]))
        self.assertEqual(run.path[1].ravel().tolist(), [6.5, 12.0])
        self.assertAlmostEqual(run.inertia, 4.0)

    def test_the_best_of_all_groupings(self) -> None:
        """For the six snails there are 2^6 ways to make two groups. None has an inertia below that of k-means."""
        least = np.inf
        for choice in product([0, 1], repeat=6):
            groups = [SNAILS[np.array(choice) == j] for j in (0, 1)]
            inertia = sum(((g - g.mean()) ** 2).sum() for g in groups if len(g))
            least = min(least, inertia)
        self.assertAlmostEqual(KMeans(2).fit(SNAILS).inertia_, least)

    def test_a_tie_goes_to_the_first_centre(self) -> None:
        """The snail in the middle of two centres is given to the one that was named first."""
        labels, squares = assign(np.array([[2.0]]), np.array([[3.0], [1.0]]))
        self.assertEqual((labels.tolist(), squares.tolist()), ([0], [1.0]))

    def test_the_same_seed_gives_the_same_groups(self) -> None:
        """And predict gives each training sample the group it has."""
        X = bees().X
        a, b = KMeans(5, seed=3).fit(X), KMeans(5, seed=3).fit(X)
        np.testing.assert_array_equal(a.centres_, b.centres_)
        np.testing.assert_array_equal(a.predict(X), a.labels_)

    def test_what_is_refused(self) -> None:
        """No groups, no restarts, an unknown start and more groups than samples."""
        for options in ({"k": 0}, {"restarts": 0}, {"start": "dice"}):
            with self.assertRaises(ValueError):
                KMeans(**options)
        with self.assertRaisesRegex(ValueError, "cannot be made of 6"):
            KMeans(7).fit(SNAILS)


class Starts(unittest.TestCase):
    def test_the_chance_of_a_pair_of_centres_by_hand(self) -> None:
        """Samples at 0, 1 and 3. The pair {0, 3} is drawn as (0, 3) with 1/3 x 9/10, or as (3, 0) with 1/3 x 9/13, in
        total 0.5308. The share in 20,000 draws is within four standard errors of it."""
        X = np.array([[0.0], [1.0], [3.0]])
        rng = np.random.default_rng(2)
        sums = np.array([plus_plus(X, 2, rng).sum() for _ in range(20_000)])
        expected = (9 / 10 + 9 / 13) / 3
        error = np.sqrt(expected * (1 - expected) / 20_000)
        self.assertLess(abs(np.mean(sums == 3.0) - expected), 4 * error)

    def test_equal_samples_do_not_stop_the_draw(self) -> None:
        """When every sample is already a centre, all the distances are 0 and any sample serves."""
        centres = plus_plus(np.ones((4, 2)), 3, np.random.default_rng(0))
        self.assertEqual(centres.tolist(), [[1.0, 1.0]] * 3)

    def test_more_trials_give_better_first_centres(self) -> None:
        """Over 100 starts in the bees, the mean inertia of the first centres is lower with five trials per step."""
        X = bees().X
        means = []
        for trials in (1, 5):
            rng = np.random.default_rng(3)
            first = [plus_plus(X, 5, rng, trials) for _ in range(100)]
            means.append(np.mean([assign(X, centres)[1].sum() for centres in first]))
        self.assertLess(means[1], means[0])

    def test_plus_plus_beats_random_starts(self) -> None:
        """It reaches the best grouping of the bees more often, with fewer iterations."""
        ours, random = starts(bees().X, 5, 200, seed=4)
        self.assertGreater(ours.best, random.best)
        self.assertLess(ours.mean_ratio, random.mean_ratio)
        self.assertLess(ours.iterations, random.iterations)


class NumberOfGroups(unittest.TestCase):
    def test_a_silhouette_by_hand(self) -> None:
        """The snail at 3 cm is at 1.5 from the others of its group on average and at 8 from the other group, so it has
        1 - 1.5/8. Alone in a group, a snail has 0."""
        s = silhouettes(SNAILS, np.array([0, 0, 0, 1, 1, 1]))
        self.assertAlmostEqual(s[2], 1 - 1.5 / 8)
        self.assertAlmostEqual(s[1], 1 - 1 / 9)
        self.assertEqual(silhouettes(SNAILS, np.array([0, 1, 1, 1, 1, 1]))[0], 0.0)

    def test_the_blocks_change_nothing(self) -> None:
        """Distances computed seven samples at a time give the silhouettes of all at once."""
        X = bees(60).X
        labels = KMeans(4).fit(X).labels_
        np.testing.assert_allclose(
            silhouettes(X, labels, block=7), silhouettes(X, labels)
        )

    def test_the_elbow_by_hand(self) -> None:
        """Inertias 100, 40, 10, 8 and 6: at k = 3 the curve is 1 - 2/4 - 4/94 = 0.457 below the straight line, more
        than anywhere else."""
        self.assertEqual(elbow([1, 2, 3, 4, 5], [100, 40, 10, 8, 6]), 3)
        with self.assertRaisesRegex(ValueError, "at least 3"):
            elbow([1, 2], [4, 2])

    def test_the_rand_index_by_hand(self) -> None:
        """Truth aaabbb, groups 112222: of the 15 pairs, 4 are together in both, 6 in the truth and 7 in the groups, so
        chance gives 6 x 7 / 15 = 2.8 and the index is (4 - 2.8) / (6.5 - 2.8)."""
        found = agreement(np.array(list("aaabbb")), np.array([1, 1, 2, 2, 2, 2]))
        self.assertEqual(found.table.tolist(), [[2, 1], [0, 3]])
        self.assertAlmostEqual(found.rand, (4 - 2.8) / (6.5 - 2.8))
        self.assertAlmostEqual(found.purity, 5 / 6)

    def test_the_names_of_the_groups_do_not_matter(self) -> None:
        """The same groups with other names have index 1, and random groups have 0 on average over 300 draws."""
        rng = np.random.default_rng(5)
        truth = np.repeat([0, 1, 2], 30)
        self.assertEqual(agreement(truth, (truth + 1) % 3 + 7).rand, 1.0)
        random = [agreement(truth, rng.integers(0, 3, 90)).rand for _ in range(300)]
        self.assertLess(abs(np.mean(random)), 4 * np.std(random) / np.sqrt(300))

    def test_three_criteria_on_bees_and_on_fog(self) -> None:
        """The silhouette and the BIC count the five hives. In the fog, where there are no groups, every criterion still
        names a number above 1: that is their limit, and the reason to look at the data."""
        hives, nothing = choose(bees().X, 7), choose(fog().X, 7)
        self.assertEqual(hives.by_silhouette, 5)
        self.assertEqual(hives.by_bic, (5, "spherical"))
        for number in (nothing.by_elbow, nothing.by_silhouette, nothing.by_bic[0]):
            self.assertGreater(number, 1)
        self.assertLess(np.nanmax(nothing.silhouettes), 0.5)

    def test_a_silhouette_needs_groups(self) -> None:
        """One group for everybody has no silhouette, and neither has one group per sample."""
        for labels in (np.zeros(6), np.arange(6)):
            with self.assertRaisesRegex(ValueError, "from 2 to 5 groups"):
                silhouette(SNAILS, labels)


if __name__ == "__main__":
    unittest.main()
