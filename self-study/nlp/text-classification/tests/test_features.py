"""The bag of words and TF-IDF: values worked out by hand, then the same matrices as scikit-learn's."""

import math
import unittest

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

from textclass.data import read_tsv
from textclass.features import BagOfWords, Tfidf, make_features
from textclass.text import Analyzer

TOY = ["pão bom", "pão ruim", "café bom bom"]
UNIGRAMS = Analyzer(1, 1)
SAMPLE_TEXTS = tuple(d.text for d in read_tsv())


class ByHand(unittest.TestCase):
    def test_the_vocabulary_is_alphabetical_and_counts_each_term(self) -> None:
        bag = BagOfWords(UNIGRAMS).fit(TOY)
        self.assertEqual(list(bag.feature_names()), ["bom", "café", "pão", "ruim"])
        np.testing.assert_array_equal(
            bag.transform(TOY).toarray(), [[1, 0, 1, 0], [0, 0, 1, 1], [2, 1, 0, 0]]
        )

    def test_binary_marks_presence_only(self) -> None:
        bag = BagOfWords(UNIGRAMS, binary=True).fit(TOY)
        self.assertEqual(
            bag.transform(["bom bom bom"]).toarray().tolist(), [[1, 0, 0, 0]]
        )

    def test_terms_outside_the_vocabulary_are_ignored(self) -> None:
        bag = BagOfWords(UNIGRAMS).fit(TOY)
        self.assertEqual(
            bag.transform(["queijo bom"]).toarray().tolist(), [[1, 0, 0, 0]]
        )
        self.assertEqual(bag.transform(["queijo"]).nnz, 0)

    def test_min_df_keeps_terms_found_in_that_many_texts(self) -> None:
        bag = BagOfWords(UNIGRAMS, min_df=2).fit(TOY)
        self.assertEqual(list(bag.feature_names()), ["bom", "pão"])
        with self.assertRaises(ValueError):
            BagOfWords(UNIGRAMS, min_df=4).fit(TOY)

    def test_idf_and_the_normalised_row(self) -> None:
        # n = 3; df(bom) = df(pão) = 2 and df(café) = df(ruim) = 1.
        tfidf = Tfidf(BagOfWords(UNIGRAMS)).fit(TOY)
        common, rare = math.log(4 / 3) + 1, math.log(4 / 2) + 1
        np.testing.assert_allclose(tfidf.idf_, [common, rare, common, rare], rtol=1e-15)
        row = tfidf.transform(["café bom bom"]).toarray()[0]
        length = math.hypot(2 * common, rare)
        np.testing.assert_allclose(
            row, [2 * common / length, rare / length, 0, 0], rtol=1e-15
        )

    def test_sublinear_tf_takes_one_plus_the_log(self) -> None:
        tfidf = Tfidf(BagOfWords(UNIGRAMS), sublinear_tf=True, norm=None).fit(TOY)
        row = tfidf.transform(["bom bom bom bom"]).toarray()[0]
        self.assertAlmostEqual(
            row[0], (1 + math.log(4)) * (math.log(4 / 3) + 1), places=14
        )

    def test_every_tfidf_row_has_unit_length(self) -> None:
        texts = [d.text for d in read_tsv()]
        X = make_features("tfidf").fit_transform(texts)
        np.testing.assert_allclose(
            np.sqrt(X.multiply(X).sum(axis=1)).A1, 1.0, rtol=1e-12
        )

    def test_an_unknown_kind_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            make_features("embeddings")


class AgainstScikitLearn(unittest.TestCase):
    """The same analyzer is given to scikit-learn, so any difference comes from the counting or weighting."""

    texts = SAMPLE_TEXTS

    def test_counts_of_unigrams_and_bigrams(self) -> None:
        for analyzer in (Analyzer(1, 2), Analyzer(1, 2, negation=True)):
            with self.subTest(negation=analyzer.negation):
                ours = BagOfWords(analyzer).fit(self.texts[:80])
                theirs = CountVectorizer(analyzer=analyzer).fit(self.texts[:80])
                self.assertEqual(
                    list(ours.feature_names()), list(theirs.get_feature_names_out())
                )
                np.testing.assert_array_equal(
                    ours.transform(self.texts[80:]).toarray(),
                    theirs.transform(self.texts[80:]).toarray(),
                )

    def test_tfidf_with_and_without_sublinear_tf_and_min_df(self) -> None:
        for sublinear, min_df in ((False, 1), (True, 1), (False, 2)):
            with self.subTest(sublinear=sublinear, min_df=min_df):
                ours = Tfidf(BagOfWords(Analyzer(1, 2), min_df), sublinear_tf=sublinear)
                theirs = TfidfVectorizer(
                    analyzer=Analyzer(1, 2), min_df=min_df, sublinear_tf=sublinear
                )
                ours.fit(self.texts[:80])
                theirs.fit(self.texts[:80])
                np.testing.assert_allclose(ours.idf_, theirs.idf_, rtol=1e-14)
                np.testing.assert_allclose(
                    ours.transform(self.texts[80:]).toarray(),
                    theirs.transform(self.texts[80:]).toarray(),
                    atol=1e-15,
                )


if __name__ == "__main__":
    unittest.main()
