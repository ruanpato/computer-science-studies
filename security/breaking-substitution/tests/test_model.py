"""The numbers of a text, the counts and the probabilities of the model."""

import random
import sys
import unittest
from collections import Counter
from itertools import pairwise

import numpy as np

from breaker import ROOT
from breaker.corpus import POCKET
from breaker.letters import (
    GAP,
    count_ngrams,
    letter_count,
    looks_grouped,
    plain_numbers,
    to_numbers,
)
from breaker.model import ADD, train, unicity_distance
from coding.substitution import LATIN, Key, in_groups, strip_accents

sys.path.append(str(ROOT / "self-study" / "nlp" / "ngram-models"))

from ngram.counts import NgramCounts, Vocabulary
from ngram.models import AddK


class Numbers(unittest.TestCase):
    def test_words_have_one_separator_between_them_and_at_each_end(self):
        self.assertEqual(to_numbers("Ab, 7 c!", True).tolist(), [26, 0, 1, 26, 2, 26])
        self.assertEqual(to_numbers("", True).tolist(), [26])

    def test_without_spaces_only_the_letters_are_left(self):
        self.assertEqual(to_numbers("Ab, 7 c!", False).tolist(), [0, 1, 2])

    def test_an_accent_the_cipher_did_not_replace_is_a_gap(self):
        self.assertEqual(to_numbers("pão", False).tolist(), [15, GAP, 14])
        self.assertEqual(count_ngrams(to_numbers("pão", False), 2, 26).sum(), 0)
        self.assertEqual(plain_numbers("pão", False).tolist(), [15, 0, 14])

    def test_the_counts_agree_with_a_counter(self):
        source = random.Random(2)
        for order in (2, 3):
            for _ in range(20):
                text = "".join(source.choices("abcé ", k=60))
                numbers = to_numbers(text, True).tolist()
                windows = zip(*(numbers[i:] for i in range(order)), strict=False)
                expected = Counter(w for w in windows if GAP not in w)
                counts = count_ngrams(np.array(numbers), order, 27)
                self.assertEqual(counts.sum(), expected.total())
                for window, count in expected.items():
                    self.assertEqual(counts[window], count)

    def test_groups_of_one_size_are_recognised(self):
        self.assertTrue(looks_grouped(in_groups("ocasodapamonhaperdida")))
        self.assertFalse(looks_grouped("o caso da pamonha perdida"))
        self.assertFalse(looks_grouped("sal mel"))
        self.assertFalse(looks_grouped(""))

    def test_accents_do_not_count_as_letters_of_the_cipher(self):
        self.assertEqual(letter_count("Pão 7"), 2)


class Probabilities(unittest.TestCase):
    def test_a_text_worked_out_by_hand(self):
        """'aba ab' is the sequence _ a b a _ a b _: after a come b twice and _ once; after b, a and _ once."""
        model = train("aba ab", True)
        a, b, separator = 0, 1, 26
        self.assertEqual(model.pair_counts[a, b], 2)
        self.assertAlmostEqual(2 ** model.pairs[a, b], (2 + 0.5) / (3 + 0.5 * 27))
        self.assertAlmostEqual(
            2 ** model.pairs[a, separator], (1 + 0.5) / (3 + 0.5 * 27)
        )
        self.assertAlmostEqual(2 ** model.pairs[b, b], 0.5 / (2 + 0.5 * 27))
        after_ab = 2 ** model.pairs[b]  # "ab" is followed by a once and by _ once
        self.assertAlmostEqual(
            2 ** model.triples[a, b, a], (1 + 4 * after_ab[a]) / (2 + 4)
        )
        self.assertAlmostEqual(model.letters[a], 3 / 5)

    def test_every_distribution_sums_to_one(self):
        text = POCKET.read_text(encoding="utf-8")
        for spaces in (True, False):
            model = train(text, spaces)
            np.testing.assert_allclose((2**model.pairs).sum(axis=1), 1)
            np.testing.assert_allclose((2**model.triples).sum(axis=2), 1)
            self.assertTrue(np.isfinite(model.triples).all())

    def test_the_pairs_are_the_letter_bigrams_of_the_ngram_work(self):
        """With each word as a sentence, its markers <s> and </s> are the separator of this model."""
        text = POCKET.read_text(encoding="utf-8") + "\nkiwi, walkyria"
        model = train(text, True)
        plain = strip_accents(text).lower()
        words = "".join(c if c in LATIN else " " for c in plain).split()
        sentences = [list(word) for word in words]
        vocabulary = Vocabulary.from_sentences(sentences, 1, open_vocabulary=False)
        reference = AddK(NgramCounts(sentences, 2, vocabulary), ADD)
        self.assertEqual(len(vocabulary), 27)
        for a in range(27):
            history = [LATIN[a]] if a < 26 else []
            for b in range(27):
                word = LATIN[b] if b < 26 else "</s>"
                if (
                    (a, b) != (26, 26)
                ):  # an empty word never happens, and the two count its context differently
                    self.assertAlmostEqual(
                        2 ** model.pairs[a, b], reference.prob(word, history), places=12
                    )

    def test_a_text_without_letters_has_no_model(self):
        with self.assertRaisesRegex(ValueError, "no letters"):
            train("7 + 7", True)

    def test_the_typical_score_is_the_one_of_the_text_itself(self):
        text = POCKET.read_text(encoding="utf-8")
        model = train(text, True)
        numbers = plain_numbers(text, True)
        total = sum(model.pairs[a, b] for a, b in pairwise(numbers))
        self.assertAlmostEqual(model.typical["pair"], total / (len(numbers) - 1))

    def test_the_unicity_distance_is_the_key_divided_by_the_redundancy(self):
        model = train(POCKET.read_text(encoding="utf-8"), False)
        redundancy = np.log2(26) + model.typical["pair"]
        self.assertAlmostEqual(unicity_distance(model) * redundancy, 88.382, places=3)

    def test_the_cipher_is_the_one_of_the_other_work(self):
        self.assertEqual(Key.__module__, "coding.substitution")


if __name__ == "__main__":
    unittest.main()
