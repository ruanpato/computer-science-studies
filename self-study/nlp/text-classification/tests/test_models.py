"""The classifier with the models of logistic-and-naive-bayes, compared with scikit-learn on the same features."""

import unittest
from dataclasses import replace

import numpy as np

from textclass.data import read_tsv
from textclass.evaluate import holdout_indices, texts_and_labels
from textclass.models import Settings, TextClassifier, classifiers, make_model

DOCUMENTS = read_tsv()
TEXTS, LABELS = texts_and_labels(DOCUMENTS)
TRAIN, TEST = holdout_indices(LABELS, 74)
TRAIN_TEXTS, TEST_TEXTS = [TEXTS[i] for i in TRAIN], [TEXTS[i] for i in TEST]


def pair(settings: Settings) -> tuple[TextClassifier, TextClassifier]:
    ours = TextClassifier(replace(settings, implementation="scratch", tol=1e-10))
    theirs = TextClassifier(replace(settings, implementation="sklearn"))
    return ours.fit(TRAIN_TEXTS, LABELS[TRAIN]), theirs.fit(TRAIN_TEXTS, LABELS[TRAIN])


class TheModelsOfTheOtherWork(unittest.TestCase):
    def test_scratch_uses_the_classes_of_logistic_and_naive_bayes(self) -> None:
        self.assertIsInstance(make_model("nb"), classifiers.MultinomialNB)
        self.assertIsInstance(make_model("lr"), classifiers.LogisticRegression)

    def test_unknown_names_are_refused(self) -> None:
        with self.assertRaises(ValueError):
            make_model("svm")
        with self.assertRaises(ValueError):
            make_model("nb", "weka")


class AgainstScikitLearn(unittest.TestCase):
    def test_naive_bayes_gives_the_same_probabilities_on_counts_and_tfidf(self) -> None:
        for features in ("counts", "binary", "tfidf"):
            with self.subTest(features=features):
                ours, theirs = pair(Settings(features=features, model="nb"))
                np.testing.assert_allclose(
                    ours.model_.feature_log_prob_,
                    theirs.model_.feature_log_prob_,
                    rtol=1e-12,
                )
                np.testing.assert_allclose(
                    ours.predict_proba(TEST_TEXTS),
                    theirs.predict_proba(TEST_TEXTS),
                    atol=1e-12,
                )

    def test_logistic_regression_reaches_the_same_weights(self) -> None:
        for features, C in (("counts", 1.0), ("tfidf", 10.0), ("tfidf", 100.0)):
            with self.subTest(features=features, C=C):
                ours, theirs = pair(Settings(features=features, model="lr", C=C))
                np.testing.assert_allclose(
                    ours.model_.coef_, theirs.model_.coef_, atol=1e-5
                )
                np.testing.assert_allclose(
                    ours.model_.intercept_, theirs.model_.intercept_, atol=1e-5
                )
                np.testing.assert_allclose(
                    ours.predict_proba(TEST_TEXTS),
                    theirs.predict_proba(TEST_TEXTS),
                    atol=1e-6,
                )
                np.testing.assert_array_equal(
                    ours.predict(TEST_TEXTS), theirs.predict(TEST_TEXTS)
                )


class Weights(unittest.TestCase):
    def test_x_dot_w_plus_b_is_the_log_odds_of_the_second_class(self) -> None:
        for model in ("nb", "lr"):
            for implementation in ("scratch", "sklearn"):
                with self.subTest(model=model, implementation=implementation):
                    classifier = TextClassifier(
                        Settings(model=model, implementation=implementation)
                    ).fit(TRAIN_TEXTS, LABELS[TRAIN])
                    w, b = classifier.weights()
                    X = classifier.transform(TEST_TEXTS)
                    p = classifier.predict_proba(TEST_TEXTS)
                    np.testing.assert_allclose(
                        X @ w + b, np.log(p[:, 1]) - np.log(p[:, 0]), atol=1e-9
                    )

    def test_three_classes_have_no_single_log_odds(self) -> None:
        labels = np.array(["a", "b", "c"] * 2)
        texts = ["pão bom", "pão ruim", "café", "bom pão", "ruim pão", "café café"]
        classifier = TextClassifier(Settings(model="nb")).fit(texts, labels)
        with self.assertRaises(ValueError):
            classifier.weights()


class Reproducible(unittest.TestCase):
    def test_the_same_settings_give_the_same_predictions(self) -> None:
        first = TextClassifier(Settings()).fit(TRAIN_TEXTS, LABELS[TRAIN])
        second = TextClassifier(Settings()).fit(TRAIN_TEXTS, LABELS[TRAIN])
        np.testing.assert_array_equal(
            first.predict_proba(TEXTS), second.predict_proba(TEXTS)
        )


if __name__ == "__main__":
    unittest.main()
