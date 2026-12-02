"""Every number of the worked examples of self-study/notes/word-embeddings.md."""

import sys
import unittest
from math import log, sqrt
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from wordvec.model import descend, gradients, losses
from wordvec.training import cbow_examples, skipgram_examples
from wordvec.vectors import Vectors
from wordvec.vocabulary import NoiseTable, Vocabulary


class NoteTest(unittest.TestCase):
    def test_the_examples_of_a_sentence_with_a_window_of_one(self):
        words = ["o", "pato", "nada", "na", "lagoa"]
        ids, sentence = np.arange(5), np.zeros(5, dtype=int)
        pairs = skipgram_examples(ids, sentence, 1, np.random.default_rng(0))
        found = {(words[a], words[b]) for a, b in zip(*pairs, strict=True)}
        self.assertEqual(
            found,
            {
                *[("o", "pato"), ("pato", "o"), ("pato", "nada"), ("nada", "pato")],
                *[("nada", "na"), ("na", "nada"), ("na", "lagoa"), ("lagoa", "na")],
            },
        )
        rows, centres = cbow_examples(ids, sentence, 1, np.random.default_rng(0))
        contexts = {
            words[centre]: {words[i] for i in row if i >= 0}
            for centre, row in zip(centres, rows, strict=True)
        }
        self.assertEqual(contexts["pato"], {"o", "nada"})
        self.assertEqual(contexts["lagoa"], {"na"})
        self.assertEqual(len(contexts), 5)

    def test_the_step_by_hand(self):
        h, u = np.array([[1.0, 0.0]]), np.array([[[log(3), 0.0], [0.0, 1.0]]])
        self.assertAlmostEqual(float(losses(h, u)[0]), 0.9808, places=4)
        by_h, by_u = gradients(h, u)
        np.testing.assert_allclose(by_h, [[-0.2747, 0.5]], atol=5e-5)
        np.testing.assert_allclose(by_u, [[[-0.25, 0], [0.5, 0]]], atol=1e-12)
        output = u[0].copy()
        descend(h, np.array([0]), by_h, 0.4)
        descend(output, np.array([0, 1]), by_u[0], 0.4)
        np.testing.assert_allclose(h, [[1.1099, -0.2]], atol=5e-5)
        np.testing.assert_allclose(output, [[1.1986, 0], [-0.2, 1]], atol=5e-5)
        scores = output @ h[0]
        np.testing.assert_allclose(scores, [1.3303, -0.4220], atol=5e-5)
        parts = np.logaddexp(0, scores * [-1, 1])
        np.testing.assert_allclose(parts, [0.2346, 0.5043], atol=5e-5)
        self.assertAlmostEqual(
            float(losses(h, output[np.newaxis])[0]), 0.7389, places=4
        )

    def test_subsampling_and_the_power_of_the_counts(self):
        vocabulary = Vocabulary(("de", "pato"), np.array([400, 9600]))
        self.assertAlmostEqual(vocabulary.keep_probabilities(1e-4)[0], 0.05)
        two = Vocabulary(("pato", "ganso"), np.array([16, 1]))
        self.assertAlmostEqual(two.noise_distribution(1)[0], 0.941, places=3)
        self.assertAlmostEqual(two.noise_distribution()[0], 8 / 9)

    def test_the_alias_table_of_three_words(self):
        table = NoiseTable(np.array([1 / 2, 1 / 3, 1 / 6]))
        np.testing.assert_allclose(table.cut, [1, 0.5, 0.5])
        self.assertEqual(table.alias.tolist(), [0, 0, 1])
        np.testing.assert_allclose(table.probabilities(), [1 / 2, 1 / 3, 1 / 6])

    def test_the_mutual_information_of_the_duck_and_the_pond(self):
        information = log(0.02 / (0.05 * 0.04))
        self.assertAlmostEqual(information, 2.3026, places=4)
        self.assertAlmostEqual(information - log(5), 0.6931, places=4)

    def test_the_analogy_on_the_plane(self):
        vectors = Vectors(
            ("pato", "patinho", "gato", "gatinho", "lagoa"),
            np.array([[0.0, 1], [1, 1], [0, 2], [1, 2], [0.1, 1]]),
        )
        np.testing.assert_allclose(vectors.unit[1], [sqrt(0.5)] * 2)
        np.testing.assert_allclose(vectors.unit[3], [0.4472, 0.8944], atol=5e-5)
        np.testing.assert_allclose(vectors.unit[4], [0.0995, 0.9950], atol=5e-5)
        answers = vectors.analogy("gato", "gatinho", "pato")
        self.assertEqual([word for word, _ in answers], ["patinho", "lagoa"])
        np.testing.assert_allclose([c for _, c in answers], [0.9487, 0.9345], atol=5e-5)
        closest = [word for word, _ in vectors.neighbours("pato") if word != "gato"]
        self.assertEqual(closest[0], "lagoa")
        self.assertAlmostEqual(vectors.similarity("pato", "lagoa"), 0.9950, places=4)


if __name__ == "__main__":
    unittest.main()
