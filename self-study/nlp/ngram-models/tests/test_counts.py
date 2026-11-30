"""The vocabulary, the padding with <s> and </s>, and the raw and continuation counts, checked by hand.

The corpus of these tests has three sentences: 'o gato come', 'o pato come' and 'o gato dorme'.
"""

import unittest

from ngram.counts import BOS, EOS, UNK, NgramCounts, Vocabulary, pad, windows

TOY = [["o", "gato", "come"], ["o", "pato", "come"], ["o", "gato", "dorme"]]


class Vocab(unittest.TestCase):
    def test_targets_are_the_words_then_end_marker_then_unknown(self) -> None:
        vocab = Vocabulary.from_sentences(TOY)
        self.assertEqual(
            vocab.targets, ["come", "dorme", "gato", "o", "pato", EOS, UNK]
        )
        self.assertNotIn(BOS, vocab)

    def test_rare_words_are_mapped_to_unknown(self) -> None:
        vocab = Vocabulary.from_sentences(TOY, min_count=2)
        self.assertEqual(vocab.targets, ["come", "gato", "o", EOS, UNK])
        self.assertEqual(vocab.map(["o", "pato", "dorme"]), ["o", UNK, UNK])

    def test_a_closed_vocabulary_has_no_unknown_and_refuses_new_words(self) -> None:
        vocab = Vocabulary.from_sentences(TOY, open_vocabulary=False)
        self.assertEqual(len(vocab), 6)
        with self.assertRaises(ValueError):
            vocab.map(["o", "sapo"])


class Padding(unittest.TestCase):
    def test_order_n_adds_n_minus_one_start_markers_and_one_end_marker(self) -> None:
        self.assertEqual(pad(["a"], 1), ["a", EOS])
        self.assertEqual(pad(["a"], 3), [BOS, BOS, "a", EOS])

    def test_windows_end_in_targets_only(self) -> None:
        self.assertEqual(
            list(windows(["a", "b"], 3, 3)),
            [(BOS, BOS, "a"), (BOS, "a", "b"), ("a", "b", EOS)],
        )
        self.assertEqual(
            list(windows(["a", "b"], 3, 2)), [(BOS, "a"), ("a", "b"), ("b", EOS)]
        )


class Counts(unittest.TestCase):
    def setUp(self) -> None:
        self.vocab = Vocabulary.from_sentences(TOY, open_vocabulary=False)

    def test_bigram_counts_of_the_three_sentences(self) -> None:
        counts = NgramCounts(TOY, 2, self.vocab)
        self.assertEqual(
            dict(counts.ngrams[2]),
            {
                (BOS, "o"): 3,
                ("o", "gato"): 2,
                ("o", "pato"): 1,
                ("gato", "come"): 1,
                ("gato", "dorme"): 1,
                ("pato", "come"): 1,
                ("come", EOS): 2,
                ("dorme", EOS): 1,
            },
        )
        self.assertEqual(counts.tokens, 12)
        self.assertEqual(counts.sentences, 3)

    def test_a_context_row_has_its_followers_their_sum_and_their_types(self) -> None:
        table = NgramCounts(TOY, 2, self.vocab).raw(2)
        self.assertEqual(table.followers[("o",)], {"gato": 2, "pato": 1})
        self.assertEqual(table.totals[("o",)], 3)
        self.assertEqual(table.types[("o",)], 2)
        self.assertEqual(table.count(("pato",), "dorme"), 0)

    def test_continuation_counts_count_the_different_words_before(self) -> None:
        unigram = NgramCounts(TOY, 2, self.vocab).continuation(1)
        # come follows gato and pato; </s> follows come and dorme; every other word follows one word.
        self.assertEqual(
            unigram.followers[()],
            {"o": 1, "gato": 1, "pato": 1, "come": 2, "dorme": 1, EOS: 2},
        )
        self.assertEqual(unigram.totals[()], 8)

    def test_trigram_model_continuation_of_bigrams(self) -> None:
        counts = NgramCounts(TOY, 3, self.vocab)
        bigram = counts.continuation(2)
        self.assertEqual(bigram.followers[("gato",)], {"come": 1, "dorme": 1})
        self.assertEqual(bigram.followers[(BOS,)], {"o": 1})
        with self.assertRaises(ValueError):
            counts.continuation(3)


if __name__ == "__main__":
    unittest.main()
