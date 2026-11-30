"""Probabilities and perplexities compared with values computed by hand on a corpus of three sentences.

Corpus: 'o gato come', 'o pato come', 'o gato dorme', with a closed vocabulary of |V| = 6 targets
(come, dorme, gato, o, pato and </s>). The bigram counts are

    <s> o: 3   o gato: 2   o pato: 1   gato come: 1   gato dorme: 1   pato come: 1   come </s>: 2   dorme </s>: 1

and the continuation counts N1+(. w) are 1 for o, gato, pato and dorme, and 2 for come and </s>, 8 in all.
The same numbers are worked out in the concept note.
"""

import math
import unittest
from fractions import Fraction as F

from ngram.counts import NgramCounts, Vocabulary
from ngram.evaluate import perplexity
from ngram.models import MLE, AddK, KneserNey, Laplace, build

TOY = [["o", "gato", "come"], ["o", "pato", "come"], ["o", "gato", "dorme"]]
HELD_OUT = [["o", "pato", "dorme"]]


def counts(order: int) -> NgramCounts:
    vocab = Vocabulary.from_sentences(TOY, open_vocabulary=False)
    return NgramCounts(TOY, order, vocab)


class ByHand(unittest.TestCase):
    def assertFraction(self, value: float, expected: F) -> None:
        self.assertAlmostEqual(value, float(expected), places=14)

    def test_maximum_likelihood_is_the_relative_frequency(self) -> None:
        model = MLE(counts(2))
        self.assertFraction(model.prob("o", []), F(1))
        self.assertFraction(model.prob("pato", ["o"]), F(1, 3))
        self.assertEqual(model.prob("dorme", ["pato"]), 0.0)

    def test_laplace_adds_one_to_every_count(self) -> None:
        model = Laplace(counts(2))
        self.assertFraction(model.prob("o", []), F(3 + 1, 3 + 6))
        self.assertFraction(model.prob("pato", ["o"]), F(1 + 1, 3 + 6))
        self.assertFraction(model.prob("dorme", ["pato"]), F(0 + 1, 1 + 6))
        self.assertFraction(model.prob("</s>", ["dorme"]), F(1 + 1, 1 + 6))

    def test_add_k_with_a_quarter(self) -> None:
        model = AddK(counts(2), 0.25)
        self.assertFraction(model.prob("gato", ["o"]), F(2 + F(1, 4), 3 + F(6, 4)))

    def test_kneser_ney_unigram_level_of_continuation_counts(self) -> None:
        # P1(w) = max(N1+(. w) - d, 0) / 8 + d * 6/8 * 1/6, with d = 1/2.
        model = KneserNey(counts(2), 0.5)
        level = model._level_prob
        self.assertFraction(level("pato", (), 1), F(1, 8))
        self.assertFraction(level("come", (), 1), F(1, 4))
        self.assertFraction(level("</s>", (), 1), F(1, 4))

    def test_interpolated_kneser_ney_bigrams(self) -> None:
        model = KneserNey(counts(2), 0.5)
        # (3 - 1/2) / 3 + (1/2)(1/3)(1/8) = 5/6 + 1/48
        self.assertFraction(model.prob("o", []), F(41, 48))
        # (1 - 1/2) / 3 + (1/2)(2/3)(1/8) = 1/6 + 1/24
        self.assertFraction(model.prob("pato", ["o"]), F(5, 24))
        # unseen after pato: (1/2)(1/1)(1/8)
        self.assertFraction(model.prob("dorme", ["pato"]), F(1, 16))
        # (1 - 1/2) / 1 + (1/2)(1/1)(1/4)
        self.assertFraction(model.prob("</s>", ["dorme"]), F(5, 8))

    def test_interpolated_kneser_ney_trigram(self) -> None:
        model = KneserNey(counts(3), 0.5)
        # bigram level: (1 - 1/2) / 2 + (1/2)(2/2)(1/8) = 5/16
        self.assertFraction(model._level_prob("dorme", ("o", "gato"), 2), F(5, 16))
        # trigram level: (1 - 1/2) / 2 + (1/2)(2/2)(5/16) = 13/32
        self.assertFraction(model.prob("dorme", ["o", "gato"]), F(13, 32))

    def test_backoff_kneser_ney_scales_the_lower_order_for_unseen_words(self) -> None:
        model = KneserNey(counts(2), 0.5, backoff=True)
        # after pato only come was seen: (1 - 1/2) / 1 = 1/2.
        self.assertFraction(model.prob("come", ["pato"]), F(1, 2))
        # alpha = (1/2) / (1 - P1(come)) = (1/2) / (3/4) = 2/3, and P1(dorme) = 1/8.
        self.assertFraction(model.prob("dorme", ["pato"]), F(2, 3) * F(1, 8))

    def test_plain_unigram_level_is_not_discounted(self) -> None:
        # With an open vocabulary <unk> is a 7th target, never seen: |V| = 7, and still 8 continuations.
        vocab = Vocabulary.from_sentences(TOY)
        both = NgramCounts(TOY, 2, vocab)
        default = KneserNey(both, 0.5)._level_prob
        plain = KneserNey(both, 0.5, lowest="plain")._level_prob
        # default: (2 - 1/2) / 8 + (1/2)(6/8)(1/7); plain: 2/8.
        self.assertFraction(default("come", (), 1), F(3, 16) + F(3, 56))
        self.assertFraction(plain("come", (), 1), F(1, 4))
        self.assertFraction(default("<unk>", (), 1), F(3, 56))
        self.assertEqual(plain("<unk>", (), 1), 0.0)
        # after o: (1 - 1/2) / 3 + (1/2)(2/3)(1/8)
        model = KneserNey(both, 0.5, lowest="plain")
        self.assertFraction(model.prob("pato", ["o"]), F(5, 24))


class PerplexityByHand(unittest.TestCase):
    """The held-out sentence 'o pato dorme' has four tokens to predict: o, pato, dorme and </s>."""

    def test_laplace_perplexity(self) -> None:
        probability = F(4, 9) * F(2, 9) * F(1, 7) * F(2, 7)  # = 16/3969
        expected = (1 / float(probability)) ** (1 / 4)
        self.assertAlmostEqual(
            perplexity(Laplace(counts(2)), HELD_OUT), expected, places=12
        )
        self.assertAlmostEqual(expected, 3.968626966596886, places=12)

    def test_kneser_ney_perplexity(self) -> None:
        probability = F(41, 48) * F(5, 24) * F(1, 16) * F(5, 8)  # = 1025/147456
        expected = (1 / float(probability)) ** (1 / 4)
        model = KneserNey(counts(2), 0.5)
        self.assertAlmostEqual(perplexity(model, HELD_OUT), expected, places=12)
        self.assertLess(expected, perplexity(Laplace(counts(2)), HELD_OUT))

    def test_maximum_likelihood_perplexity_is_infinite_on_an_unseen_bigram(
        self,
    ) -> None:
        self.assertTrue(math.isinf(perplexity(MLE(counts(2)), HELD_OUT)))

    def test_perplexity_of_the_training_text_under_the_unigram_mle(self) -> None:
        # unigram counts: o 3, gato 2, pato 1, come 2, dorme 1, </s> 3, out of 12 tokens.
        log_p = (
            3 * math.log(3 / 12) * 2 + 2 * math.log(2 / 12) * 2 + 2 * math.log(1 / 12)
        )
        expected = math.exp(-log_p / 12)
        self.assertAlmostEqual(perplexity(MLE(counts(1)), TOY), expected, places=12)


class Options(unittest.TestCase):
    def test_build_names_every_method(self) -> None:
        for method in ("mle", "laplace", "add-k", "kn", "kn-backoff"):
            self.assertGreater(build(method, counts(2)).prob("gato", ["o"]), 0.0)
        with self.assertRaises(ValueError):
            build("witchcraft", counts(2))

    def test_parameters_out_of_range_are_refused(self) -> None:
        with self.assertRaises(ValueError):
            AddK(counts(2), 0.0)
        with self.assertRaises(ValueError):
            KneserNey(counts(2), 1.5)
        with self.assertRaises(ValueError):
            KneserNey(counts(2), 1.0, backoff=True)
        with self.assertRaises(ValueError):
            NgramCounts(TOY, 0, Vocabulary.from_sentences(TOY))

    def test_a_short_history_is_padded_and_a_long_one_is_cut(self) -> None:
        model = KneserNey(counts(3), 0.5)
        self.assertEqual(model.context([]), ("<s>", "<s>"))
        self.assertEqual(model.context(["come", "o", "gato"]), ("o", "gato"))


if __name__ == "__main__":
    unittest.main()
