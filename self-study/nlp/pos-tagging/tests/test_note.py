"""Every number of the worked examples of the concept note self-study/notes/part-of-speech-tagging.md."""

import unittest
from fractions import Fraction

import numpy as np

from postag.corpus import read_sample
from postag.tagger import HmmTagger, MostFrequentTag, Settings

SENTENCES = read_sample(
    [
        "o/DET pato/NOUN nada/VERB",
        "o/DET gato/NOUN diz/VERB nada/PRON",
        "a/DET pata/NOUN nada/VERB",
    ]
).sentences
WORDS = ["o", "gato", "diz", "nada"]
RIGHT = ["DET", "NOUN", "VERB", "PRON"]
WRONG = ["DET", "NOUN", "VERB", "VERB"]
TAGGER = HmmTagger(SENTENCES, Settings(order=2, word_strength=0, bigram_strength=1))
DET, NOUN, PRON, VERB = range(4)
END = 4


class ThreeSentences(unittest.TestCase):
    def test_the_transitions_after_a_verb(self) -> None:
        """Counts 1 to PRON and 2 to the end, with the overall shares as a prior worth one observation."""
        row = TAGGER.bigram[VERB]
        self.assertAlmostEqual(row[PRON], float(Fraction(14, 52)))
        self.assertAlmostEqual(row[VERB], float(Fraction(3, 52)))
        self.assertAlmostEqual(row[END], float(Fraction(29, 52)))
        self.assertAlmostEqual(TAGGER.bigram[PRON][END], float(Fraction(8, 13)))

    def test_the_scores_of_nada(self) -> None:
        """P(tag | nada) / P(tag) is 20/9 for the verb and 10/3 for the pronoun."""
        row = TAGGER.scores(["o", "nada"])[1]
        np.testing.assert_allclose(row[[VERB, PRON]], [20 / 9, 10 / 3])

    def test_the_baseline_is_wrong_and_the_model_right(self) -> None:
        self.assertEqual(MostFrequentTag(SENTENCES).tag(WORDS).tags, WRONG)
        found = TAGGER.tag(WORDS, confidence=True)
        self.assertEqual(found.tags, RIGHT)
        self.assertAlmostEqual(found.confidence[3], 0.8854, places=4)

    def test_the_two_endings_compared(self) -> None:
        """0.5523 for the pronoun against 0.0715 for the verb, 7.72 times as much."""
        pronoun = Fraction(14, 52) * Fraction(10, 3) * Fraction(8, 13)
        verb = Fraction(3, 52) * Fraction(20, 9) * Fraction(29, 52)
        self.assertAlmostEqual(float(pronoun), 0.5523, places=4)
        self.assertAlmostEqual(float(verb), 0.0715, places=4)
        ratio = TAGGER.log_score(WORDS, RIGHT) - TAGGER.log_score(WORDS, WRONG)
        self.assertAlmostEqual(np.exp(ratio), float(pronoun / verb))
        self.assertAlmostEqual(float(pronoun / verb), 7.72, places=2)


if __name__ == "__main__":
    unittest.main()
