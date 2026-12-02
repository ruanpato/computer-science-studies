"""The fold generators: by hand, and as properties over many random sizes and labels."""

import unittest

import numpy as np

from validation.folds import KFold, RepeatedFolds, StratifiedKFold, is_partition


class Folds(unittest.TestCase):
    def test_ten_samples_in_four_folds_by_hand(self) -> None:
        """10 = 3 + 3 + 2 + 2: without shuffling, the first two folds hold one sample more."""
        folds = [validation.tolist() for _, validation in KFold(4).split(np.zeros(10))]
        self.assertEqual(folds, [[0, 1, 2], [3, 4, 5], [6, 7], [8, 9]])

    def test_stratified_folds_by_hand(self) -> None:
        """Seven labels, a a b a a b b, dealt to 3 folds: each fold gets as many of each class as its hand says."""
        y = np.array(list("aabaabb"))
        classes, hands = StratifiedKFold(3).counts(y)
        self.assertEqual(classes.tolist(), ["a", "b"])
        # The sorted deck is a a a a b b b. Fold 0 is dealt cards 0, 3 and 6 (a, a, b), fold 1 cards 1 and 4
        # (a, b), fold 2 cards 2 and 5 (a, b).
        self.assertEqual(hands.tolist(), [[2, 1], [1, 1], [1, 1]])
        # The four a (samples 0, 1, 3, 4) fill folds 0 0 1 2, and the three b (2, 5, 6) folds 0 1 2.
        self.assertEqual(StratifiedKFold(3).fold_of(y).tolist(), [0, 0, 0, 1, 2, 1, 2])

    def test_folds_are_disjoint_and_cover_the_data(self) -> None:
        """For 200 random sizes, numbers of folds and labels, every sample is held out exactly once, and the
        training part is the rest."""
        rng = np.random.default_rng(5)
        for trial in range(200):
            k = int(rng.integers(2, 11))
            n = int(rng.integers(4 * k, 200))
            y = rng.permutation(np.arange(n) % int(rng.integers(1, 5)))
            seed = None if trial % 2 else trial
            for splitter in (KFold(k, seed), StratifiedKFold(k, seed)):
                with self.subTest(n=n, splitter=splitter):
                    splits = list(splitter.split(np.zeros(n), y))
                    self.assertEqual(len(splits), splitter.get_n_splits())
                    self.assertTrue(is_partition(splits, n))
                    sizes = [len(validation) for _, validation in splits]
                    self.assertLessEqual(max(sizes) - min(sizes), 1)

    def test_stratified_folds_keep_the_share_of_every_class(self) -> None:
        """For 100 random sets of unequal classes, two folds never differ by more than one sample of a class."""
        rng = np.random.default_rng(6)
        for trial in range(100):
            k = int(rng.integers(2, 8))
            totals = rng.integers(k, 60, int(rng.integers(2, 6)))
            y = rng.permutation(np.repeat(np.arange(len(totals)), totals))
            folds = StratifiedKFold(k, trial).fold_of(y)
            for label in range(len(totals)):
                counts = np.bincount(folds[y == label], minlength=k)
                self.assertLessEqual(counts.max() - counts.min(), 1)

    def test_a_partition_check_notices_a_shared_and_a_missing_sample(self) -> None:
        """is_partition refuses folds that overlap, folds that forget a sample and a training part that leaks."""
        a, b = np.array([0, 1]), np.array([2, 3])
        self.assertTrue(is_partition([(b, a), (a, b)], 4))
        self.assertFalse(is_partition([(b, a), (a, np.array([1, 2, 3]))], 4))
        self.assertFalse(is_partition([(b, a), (a, np.array([2]))], 4))
        self.assertFalse(is_partition([(np.arange(4), a), (a, b)], 4))

    def test_the_seed_decides_the_folds(self) -> None:
        """The same seed gives the same folds, and another seed gives others."""
        y = np.repeat([0, 1], 30)
        for splitter in (KFold, StratifiedKFold):
            first, again, other = (
                np.concatenate([v for _, v in splitter(5, seed).split(y, y)])
                for seed in (1, 1, 2)
            )
            np.testing.assert_array_equal(first, again)
            self.assertFalse(np.array_equal(first, other))

    def test_repeated_folds_cut_the_data_again_each_time(self) -> None:
        """Three repetitions of 4 folds are 12 splits: three partitions, no two alike."""
        y = np.repeat([0, 1], 20)
        splits = list(RepeatedFolds(StratifiedKFold(4, 9), 3).split(y, y))
        cuts = [splits[4 * r : 4 * r + 4] for r in range(3)]
        self.assertEqual(len(splits), 12)
        self.assertTrue(all(is_partition(cut, 40) for cut in cuts))
        self.assertFalse(np.array_equal(cuts[0][0][1], cuts[1][0][1]))

    def test_impossible_folds_are_refused(self) -> None:
        """One fold, more folds than samples, a class too small to stratify and a repetition without a seed."""
        with self.assertRaisesRegex(ValueError, "at least 2 folds"):
            KFold(1).fold_of(10)
        with self.assertRaisesRegex(ValueError, "cannot be cut"):
            KFold(11).fold_of(10)
        with self.assertRaisesRegex(ValueError, "class 1 has 3 samples"):
            StratifiedKFold(5).fold_of(np.repeat([0, 1], [20, 3]))
        with self.assertRaisesRegex(ValueError, "need a seed"):
            RepeatedFolds(KFold(5), 3)


if __name__ == "__main__":
    unittest.main()
