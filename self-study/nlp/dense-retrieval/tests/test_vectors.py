"""The mean of the word vectors, worked by hand, and the vectors of the sentence model."""

import math
import unittest

import numpy as np
from support import needs, paths
from wordvec.vectors import Vectors

from dense.vectors import SentenceModel, WordMean, cosine

WORDS = Vectors(
    ("pato", "lagoa", "de", "prefeitura"),
    np.array([[2.0, 0.0], [0.0, 1.0], [1.0, 1.0], [-1.0, 0.0]], dtype=np.float32),
)


class WordMeanTest(unittest.TestCase):
    def test_the_vector_is_the_mean_of_the_words_with_length_1(self):
        found = WordMean(WORDS).embed(["O pato, 3 vezes, na lagoa!"])[0]
        np.testing.assert_allclose(found, np.array([2, 1]) / math.sqrt(5), rtol=1e-6)

    def test_the_order_of_the_words_does_not_count(self):
        a, b = WordMean(WORDS).embed(["pato de lagoa", "lagoa de pato"])
        np.testing.assert_allclose(a, b)

    def test_a_rare_word_weighs_more(self):
        """In three passages, "de" is in all and weighs ln(4/4) = 0; "pato" is in one and weighs ln(4/2)."""
        passages = ["pato de lagoa", "lagoa de lama", "de novo"]
        mean = WordMean(WORDS, passages)
        np.testing.assert_allclose(mean.weights[:3], [math.log(2), math.log(4 / 3), 0])
        x, y = 2 * math.log(2), math.log(4 / 3)
        found = mean.embed(["pato de lagoa"])[0]
        np.testing.assert_allclose(found, np.array([x, y]) / math.hypot(x, y), rtol=1e-6)  # fmt: skip

    def test_a_text_without_known_words_has_no_direction(self):
        found = WordMean(WORDS).embed(["processo 1987", ""])
        self.assertFalse(found.any())
        self.assertEqual(cosine(found[0], found[1]), 0)


@needs(*paths.SENTENCE)
class SentenceModelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = SentenceModel(*(d.path for d in paths.SENTENCE), threads=2)

    def test_the_batch_does_not_change_the_vectors(self):
        """The short texts of a batch are filled up, and the model must not look at the filling."""
        texts = ["Pato.", "A capivara atravessa a avenida às 17h, sem pressa.", "O buraco da rua " * 12]  # fmt: skip
        together = self.model.embed(texts)
        alone = np.concatenate([self.model.embed([text]) for text in texts])
        np.testing.assert_allclose(together, alone, atol=2e-5)
        np.testing.assert_allclose(np.linalg.norm(together, axis=1), 1, rtol=1e-5)

    def test_sentences_that_say_the_same_are_closer_than_sentences_that_share_words(
        self,
    ):
        one, same, words = self.model.embed(
            [
                "O prefeito cancelou a reunião.",
                "O encontro foi desmarcado pelo chefe da prefeitura.",
                "O prefeito comprou um pastel na feira.",
            ]
        )
        self.assertGreater(float(one @ same), float(one @ words))


if __name__ == "__main__":
    unittest.main()
