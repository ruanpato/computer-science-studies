"""The estimate with a prior, the forms of the words, and the guesses for words never seen."""

import unittest
from fractions import Fraction

import numpy as np

from postag.corpus import read_sample
from postag.data import load_sample
from postag.lexicon import Lexicon, shape
from postag.smoothing import with_prior
from postag.tagger import tag_set


class Prior(unittest.TestCase):
    def test_counts_and_prior_are_weighted_by_their_sizes(self) -> None:
        """Counts 2 and 0 with a prior 0.4, 0.6 worth two observations: (2 + 0.8) / 4 = 0.7."""
        estimate = with_prior(np.array([2.0, 0.0]), np.array([0.4, 0.6]), 2)
        np.testing.assert_allclose(estimate, [0.7, 0.3])

    def test_without_counts_the_prior_and_without_strength_the_shares(self) -> None:
        prior = np.array([0.25, 0.75])
        counts = np.array([[0.0, 0.0], [1.0, 3.0]])
        np.testing.assert_allclose(with_prior(counts, prior, 5)[0], prior)
        np.testing.assert_allclose(with_prior(counts, prior, 0), [prior, [0.25, 0.75]])

    def test_it_is_the_mean_of_the_beta_posterior_for_two_outcomes(self) -> None:
        """13 of 20 with a Beta(4, 6) prior: 17/30, as in the Beta-Binomial work."""
        estimate = with_prior(np.array([13.0, 7.0]), np.array([0.4, 0.6]), 10)
        self.assertAlmostEqual(estimate[0], float(Fraction(17, 30)))


class Forms(unittest.TestCase):
    def test_the_shape_of_a_word(self) -> None:
        cases = [
            ("1.000", 2, "digit"),
            ("Marreca", 2, "capital"),
            ("Marreca", 0, "first"),
            ("pato", 0, "lower"),
            (",", 3, "lower"),
        ]
        for word, position, expected in cases:
            self.assertEqual(shape(word, position), expected)

    def test_the_capital_that_starts_a_sentence_is_not_another_word(self) -> None:
        """'O' and 'o' share their counts; a name that is never in lower case keeps its capital."""
        sentences = read_sample(
            ["O/DET pato/NOUN e/CCONJ o/DET Quincas/PROPN", "Quincas/PROPN nada/VERB"]
        ).sentences
        lexicon = Lexicon(sentences, tag_set(sentences))
        self.assertEqual(lexicon.entry("O", 0), "o")
        self.assertEqual(lexicon.entry("O", 3), "O")
        self.assertEqual(lexicon.entry("Quincas", 0), "Quincas")
        self.assertEqual(lexicon.counts["o"].sum(), 2)
        self.assertTrue(lexicon.known("E", 0))
        self.assertFalse(lexicon.known("E", 1))


class Guesses(unittest.TestCase):
    def setUp(self) -> None:
        sentences = load_sample().train.sentences
        self.lexicon = Lexicon(sentences, tag_set(sentences))

    def best(self, word: str, position: int = 3) -> str:
        return self.lexicon.tags[int(self.lexicon.guess(word, position).argmax())]

    def test_every_estimate_is_a_distribution_without_zeros(self) -> None:
        for word in ("lagoa", "nada", "xilofone", "Anacleto", "2031", "!", "a"):
            for position in (0, 4):
                row = self.lexicon.probabilities(word, position)
                self.assertAlmostEqual(row.sum(), 1)
                self.assertGreater(row.min(), 0)

    def test_the_ending_the_capital_and_the_digits_point_to_a_tag(self) -> None:
        """-ção from natação and votação, -ando from nadando and cantando, names and numbers."""
        self.assertEqual(self.best("inauguração"), "NOUN")
        self.assertEqual(self.best("dançando"), "VERB")
        self.assertEqual(self.best("Anacleto"), "PROPN")
        self.assertEqual(self.best("75"), "NUM")

    def test_a_longer_ending_that_was_seen_says_more(self) -> None:
        """In the sample, words in -ando are verbs, so 'dançando' is a surer verb than the ending -o alone."""
        verb = self.lexicon.tags.index("VERB")
        self.assertGreater(
            self.lexicon.guess("dançando", 3)[verb], self.lexicon.guess("xo", 3)[verb]
        )

    def test_a_word_seen_once_listens_to_its_counts_more_than_to_its_form(self) -> None:
        """'funda' was seen once as an adjective, although the sample has more nouns in -a."""
        row = self.lexicon.probabilities("funda", 3)
        self.assertEqual(self.lexicon.tags[int(row.argmax())], "ADJ")


if __name__ == "__main__":
    unittest.main()
