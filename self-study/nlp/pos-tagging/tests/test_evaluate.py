"""The measures: a small report counted by hand, and the comparisons on the sample."""

import unittest
from collections.abc import Sequence

import numpy as np

from postag.corpus import read_sample
from postag.data import load_sample
from postag.evaluate import contenders, evaluate, tune
from postag.lexicon import Lexicon
from postag.tagger import Settings, Tagged, tag_set

PARTS = load_sample()


class AllNouns:
    """Says NOUN to everything."""

    name = "all nouns"

    def __init__(self) -> None:
        sentences = read_sample(["o/DET pato/NOUN nada/VERB"]).sentences
        self.lexicon = Lexicon(sentences, tag_set(sentences))

    def tag(self, words: Sequence[str]) -> Tagged:
        return Tagged(["NOUN"] * len(words), None)


class ByHand(unittest.TestCase):
    def setUp(self) -> None:
        """Two sentences and four words, all tagged NOUN; gato was never seen."""
        sentences = read_sample(["o/DET pato/NOUN nada/VERB", "gato/NOUN"]).sentences
        self.report = evaluate(AllNouns(), sentences)

    def test_accuracy_of_all_known_and_unknown_words_and_of_sentences(self) -> None:
        """Right: pato (known) and gato (unknown), 2 of 4 words; and 1 of 2 sentences."""
        self.assertEqual(self.report.accuracy, 2 / 4)
        self.assertEqual(self.report.known, (1, 3))
        self.assertEqual(self.report.unknown, (1, 1))
        self.assertEqual(self.report.sentence_accuracy, 1 / 2)

    def test_the_confusion_matrix_and_the_scores_of_each_tag(self) -> None:
        self.assertEqual(self.report.tags, ("DET", "NOUN", "VERB"))
        np.testing.assert_array_equal(
            self.report.matrix, [[0, 1, 0], [0, 2, 0], [0, 1, 0]]
        )
        noun = self.report.scores()[1]
        self.assertEqual((noun.precision, noun.recall), (2 / 4, 2 / 2))
        self.assertAlmostEqual(noun.f1, 2 / 3)
        self.assertEqual(self.report.scores()[0].f1, 0)

    def test_the_mistakes_come_with_their_words(self) -> None:
        self.assertEqual(
            self.report.confusions(5),
            [("DET", "NOUN", 1, ["o"]), ("VERB", "NOUN", 1, ["nada"])],
        )


class OnTheSample(unittest.TestCase):
    def test_every_hidden_markov_model_beats_the_most_frequent_tag(self) -> None:
        """On the 12 sentences kept apart, each model is right more often than the baseline, and on unknown
        words the suffix and the shape together are better than neither."""
        reports = {
            name: evaluate(make(PARTS.train.sentences), PARTS.test.sentences)
            for name, make in contenders(Settings())
        }
        baseline = reports.pop("most frequent tag")
        for report in reports.values():
            self.assertGreater(report.accuracy, baseline.accuracy)
        self.assertGreater(
            reports["bigram, with both"].unknown_accuracy,
            reports["bigram, rare words only"].unknown_accuracy,
        )

    def test_the_same_text_gives_the_same_report(self) -> None:
        make = dict(contenders(Settings()))["trigram, with both"]
        first, second = (
            evaluate(make(PARTS.train.sentences), PARTS.test.sentences)
            for _ in range(2)
        )
        np.testing.assert_array_equal(first.matrix, second.matrix)

    def test_tuning_keeps_a_value_only_when_it_is_better(self) -> None:
        steps = list(
            tune(PARTS.train.sentences, PARTS.dev.sentences, Settings(order=2))
        )
        best = steps[0][2]
        for _, _, accuracy, chosen in steps[1:]:
            self.assertEqual(chosen, accuracy > best)
            best = max(best, accuracy)


if __name__ == "__main__":
    unittest.main()
