"""Every number of the worked examples of the concept note self-study/notes/text-classification.md."""

import math
import unittest

import numpy as np

from textclass.evaluate import score
from textclass.features import BagOfWords, Tfidf
from textclass.models import Settings, TextClassifier
from textclass.text import Analyzer

TEXTS = ["pão bom", "café bom bom", "pão ruim", "café frio"]
LABELS = ["positive", "positive", "negative", "negative"]
UNIGRAMS = Analyzer(1, 1)


class FromATextToAVector(unittest.TestCase):
    def test_the_bag_of_words_of_the_four_texts(self) -> None:
        bag = BagOfWords(UNIGRAMS).fit(TEXTS)
        self.assertEqual(
            list(bag.feature_names()), ["bom", "café", "frio", "pão", "ruim"]
        )
        np.testing.assert_array_equal(
            bag.transform(TEXTS).toarray(),
            [[1, 0, 0, 1, 0], [2, 1, 0, 0, 0], [0, 0, 0, 1, 1], [0, 1, 1, 0, 0]],
        )

    def test_idf_and_the_rows_of_pao_ruim_and_cafe_bom_bom(self) -> None:
        tfidf = Tfidf(BagOfWords(UNIGRAMS)).fit(TEXTS)
        np.testing.assert_allclose(
            tfidf.idf_.round(4), [1.5108, 1.5108, 1.9163, 1.5108, 1.9163]
        )
        rows = tfidf.transform(["pão ruim", "café bom bom"]).toarray()
        self.assertAlmostEqual(
            math.hypot(tfidf.idf_[3], tfidf.idf_[4]), 2.4402, places=4
        )
        np.testing.assert_allclose(rows[0].round(4), [0, 0, 0, 0.6191, 0.7853])
        np.testing.assert_allclose(rows[1].round(4), [0.8944, 0.4472, 0, 0, 0])


class NaiveBayesOnWords(unittest.TestCase):
    classifier = TextClassifier(Settings(features="counts", model="nb", high=1)).fit(
        TEXTS, LABELS
    )

    def test_the_word_probabilities_and_weights_of_the_table(self) -> None:
        model = self.classifier.model_
        np.testing.assert_allclose(
            np.exp(model.feature_log_prob_[1]), [0.4, 0.2, 0.1, 0.2, 0.1]
        )
        np.testing.assert_allclose(
            np.exp(model.feature_log_prob_[0]), [1, 2, 2, 2, 2] / np.float64(9)
        )
        w, b = self.classifier.weights()
        np.testing.assert_allclose(
            w.round(4), [1.2809, -0.1054, -0.7985, -0.1054, -0.7985]
        )
        self.assertAlmostEqual(b, 0.0, places=15)

    def test_the_two_new_texts(self) -> None:
        p = self.classifier.predict_proba(["café bom", "pão frio"])[:, 1]
        self.assertAlmostEqual(math.log(p[0] / (1 - p[0])), 1.1756, places=4)
        self.assertAlmostEqual(p[0], 0.7642, places=4)
        self.assertAlmostEqual(math.log(p[1] / (1 - p[1])), -0.9039, places=4)
        self.assertAlmostEqual(p[1], 0.2883, places=4)


class MeasuringHonestly(unittest.TestCase):
    def test_precision_recall_and_f1_of_the_note(self) -> None:
        y_true = ["+"] * 4 + ["-"] * 6
        y_pred = ["+", "+", "+", "-", "+", "+", "-", "-", "-", "-"]
        s = score(y_true, y_pred, ["+", "-"])
        self.assertAlmostEqual(s.accuracy, 7 / 10)
        self.assertAlmostEqual(s.f1, (2 / 3 + 8 / 11) / 2)
        self.assertAlmostEqual(round(s.f1, 4), 0.6970)


if __name__ == "__main__":
    unittest.main()
