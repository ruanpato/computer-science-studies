"""Tokens, n-grams and the mark of negation, on short hand-written texts."""

import unittest

from textclass.text import Analyzer, is_negation, ngrams, tokenize


class Tokens(unittest.TestCase):
    def test_words_are_folded_to_lower_case_and_punctuation_is_dropped(self) -> None:
        self.assertEqual(
            tokenize("O Pão, a BROA; o café."), ["o", "pão", "a", "broa", "o", "café"]
        )

    def test_apostrophes_hyphens_and_numbers_stay_inside_their_token(self) -> None:
        self.assertEqual(
            tokenize("Don't diz-lhe 2,5 pães e 3.14 bolos"),
            ["don't", "diz-lhe", "2,5", "pães", "e", "3.14", "bolos"],
        )

    def test_exclamation_and_question_marks_are_tokens(self) -> None:
        self.assertEqual(
            tokenize("Ótimo!!! Sério?"), ["ótimo", "!", "!", "!", "sério", "?"]
        )

    def test_an_empty_text_has_no_tokens(self) -> None:
        self.assertEqual(tokenize("  ...  "), [])


class Negation(unittest.TestCase):
    def test_words_after_a_negation_are_marked_until_the_next_punctuation(self) -> None:
        self.assertEqual(
            tokenize("Não é ruim, é ótimo", negation=True),
            ["não", "not_é", "not_ruim", "é", "ótimo"],
        )

    def test_english_contractions_count_with_and_without_the_apostrophe(self) -> None:
        self.assertEqual(
            tokenize("It doesn't work. I dont like it", negation=True),
            ["it", "doesn't", "not_work", "i", "dont", "not_like", "not_it"],
        )
        for word in ("not", "never", "can't", "won’t", "nunca", "nem", "cant"):
            with self.subTest(word=word):
                self.assertTrue(is_negation(word))
        for word in ("want", "event", "know", "nado"):
            with self.subTest(word=word):
                self.assertFalse(is_negation(word))

    def test_without_the_option_nothing_is_marked(self) -> None:
        self.assertEqual(tokenize("not good"), ["not", "good"])


class Ngrams(unittest.TestCase):
    def test_unigrams_then_bigrams_in_order(self) -> None:
        self.assertEqual(
            ngrams(["o", "pão", "é", "bom"], 1, 2),
            ["o", "pão", "é", "bom", "o pão", "pão é", "é bom"],
        )

    def test_a_text_shorter_than_n_has_no_ngram_of_that_order(self) -> None:
        self.assertEqual(ngrams(["só"], 2, 3), [])

    def test_a_wrong_range_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            ngrams(["a"], 2, 1)

    def test_the_analyzer_joins_tokens_and_ngrams(self) -> None:
        self.assertEqual(
            Analyzer(1, 2, negation=True)("não gostei"),
            ["não", "not_gostei", "não not_gostei"],
        )


if __name__ == "__main__":
    unittest.main()
