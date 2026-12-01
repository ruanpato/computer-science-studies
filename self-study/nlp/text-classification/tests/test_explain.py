"""The weights of the terms, the explanation of one decision and the groups of the error analysis."""

import unittest

from textclass.data import read_tsv
from textclass.errors import CAUSES, analyse, cause, group_counts
from textclass.evaluate import texts_and_labels
from textclass.explain import explain, top_features
from textclass.models import Settings, TextClassifier
from textclass.text import tokenize

TEXTS, LABELS = texts_and_labels(read_tsv())


def trained(model: str) -> TextClassifier:
    return TextClassifier(Settings(model=model)).fit(TEXTS, LABELS)


class Explanations(unittest.TestCase):
    def test_contributions_and_bias_add_up_to_the_score_of_the_model(self) -> None:
        for model in ("nb", "lr"):
            classifier = trained(model)
            for text in (
                "O café é ótimo!",
                "Pão frio e caro, não recomendo.",
                "queijo",
            ):
                with self.subTest(model=model, text=text):
                    why = explain(classifier, text)
                    p = classifier.predict_proba([text])[0]
                    self.assertAlmostEqual(
                        why.bias + sum(c for _, c in why.contributions),
                        why.score,
                        places=12,
                    )
                    self.assertAlmostEqual(why.probability, max(p), places=9)
                    self.assertEqual(why.predicted, classifier.predict([text])[0])

    def test_contributions_come_largest_first_and_unseen_words_are_listed(self) -> None:
        why = explain(trained("lr"), "Pousada horrível, cheia de jacarés")
        sizes = [abs(c) for _, c in why.contributions]
        self.assertEqual(sizes, sorted(sizes, reverse=True))
        self.assertIn("jacarés", why.unknown)
        self.assertEqual(why.predicted, "negative")

    def test_the_top_features_point_the_right_way(self) -> None:
        for model in ("nb", "lr"):
            with self.subTest(model=model):
                top = top_features(trained(model), 10)
                self.assertEqual(set(top), {"negative", "positive"})
                self.assertIn("adorei", {t for t, _ in top["positive"]})
                self.assertIn("péssimo", {t for t, _ in top["negative"]})
                self.assertTrue(all(w > 0 for pairs in top.values() for _, w in pairs))


class ErrorGroups(unittest.TestCase):
    def test_each_rule_on_a_hand_written_text(self) -> None:
        cases = [
            ("I was not disappointed", 0.0, 3.0, "negation"),
            # "sem" is a negation, and the negation rule comes before the contrast rule.
            ("Bonito, mas sem graça", 0.0, 3.0, "negation"),
            ("Bonito, mas chato demais", 0.0, 3.0, "contrast"),
            ("Quack quack quack quack", 0.75, 3.0, "unknown words"),
            ("Pão!", 0.0, 3.0, "short"),
            ("O pão chegou às oito em ponto", 0.0, 0.4, "weak evidence"),
            ("O pão chegou às oito em ponto", 0.0, -2.5, "other"),
        ]
        for text, share, score, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(cause(tokenize(text), share, score), expected)

    def test_every_mistake_lands_in_one_group(self) -> None:
        classifier = TextClassifier(Settings(model="nb")).fit(TEXTS[::2], LABELS[::2])
        mistakes = analyse(classifier, list(TEXTS[1::2]), LABELS[1::2])
        wrong = sum(classifier.predict(list(TEXTS[1::2])) != LABELS[1::2])
        counts = group_counts(mistakes)
        self.assertEqual(list(counts), list(CAUSES))
        self.assertEqual(sum(counts.values()), wrong)
        self.assertTrue(all(m.true != m.explanation.predicted for m in mistakes))


if __name__ == "__main__":
    unittest.main()
