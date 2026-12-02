"""The vocabulary, the subsampling, the negative table and the text as numbers."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from wordvec.vocabulary import NoiseTable, Vocabulary, encode

SENTENCES = [
    ["o", "pato", "nada"],
    ["o", "pato", "e", "o", "gato"],
    ["o", "gato", "não", "nada"],
]


class VocabularyTest(unittest.TestCase):
    def test_words_go_from_the_most_to_the_least_frequent(self):
        vocabulary = Vocabulary.build(SENTENCES, 2)
        self.assertEqual(vocabulary.words, ("o", "gato", "nada", "pato"))
        self.assertEqual(vocabulary.counts.tolist(), [4, 2, 2, 2])

    def test_a_minimum_that_leaves_one_word_is_refused(self):
        with self.assertRaisesRegex(ValueError, "fewer than two words"):
            Vocabulary.build(SENTENCES, 4)

    def test_words_outside_the_vocabulary_disappear_and_sentences_stay_apart(self):
        vocabulary = Vocabulary.build(SENTENCES, 2)
        text = encode(SENTENCES, vocabulary)
        self.assertEqual(
            [vocabulary.words[i] for i in text.ids],
            ["o", "pato", "nada", "o", "pato", "o", "gato", "o", "gato", "nada"],
        )
        self.assertEqual(text.sentence.tolist(), [0, 0, 0, 1, 1, 1, 1, 2, 2, 2])

    def test_subsampling_keeps_the_square_root_of_the_threshold_over_the_share(self):
        # Shares 0.4, 0.2, 0.2 and 0.2 with the threshold 0.1: sqrt(1/4) and sqrt(1/2).
        keep = Vocabulary.build(SENTENCES, 2).keep_probabilities(0.1)
        np.testing.assert_allclose(keep, [0.5, *[0.5**0.5] * 3])
        rare = Vocabulary.build(SENTENCES, 2).keep_probabilities(0.9)
        np.testing.assert_array_equal(rare, np.ones(4))


class NoiseTableTest(unittest.TestCase):
    def test_the_slots_add_up_to_the_distribution(self):
        rng = np.random.default_rng(0)
        for size in (2, 3, 17, 1000):
            distribution = rng.dirichlet(np.full(size, 0.1))
            table = NoiseTable(distribution)
            np.testing.assert_allclose(table.probabilities(), distribution, atol=1e-12)

    def test_draws_follow_the_distribution(self):
        # 200,000 draws of 4 words: the standard deviation of each share is at most 0.0011.
        counts = Vocabulary.build(SENTENCES, 2)
        expected = np.array([4, 2, 2, 2]) ** 0.75
        table = NoiseTable(counts.noise_distribution())
        drawn = table.draw(np.random.default_rng(1), (100_000, 2))
        share = np.bincount(drawn.ravel()) / drawn.size
        np.testing.assert_allclose(share, expected / expected.sum(), atol=0.005)


if __name__ == "__main__":
    unittest.main()
