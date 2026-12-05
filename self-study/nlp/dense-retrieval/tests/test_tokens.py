"""The subword tokens: a vocabulary made by hand, and those of the two models beside the library that published them."""

import random
import unittest

from support import byte_tokens, needs, paths

from dense.reference import TEXTS, odd_texts, same_tokens
from dense.tokens import Subwords, byte_characters, padded


class HandTest(unittest.TestCase):
    def test_the_pair_with_the_lowest_number_is_joined_first(self):
        """ "pato" is a token. "patos" is not, so its letters are joined two by two: pa, then to, then pato."""
        tokens = byte_tokens()
        self.assertEqual(tokens.encode("pato"), [258])
        self.assertEqual(tokens.encode("patos"), [258, ord("s")])
        self.assertEqual(tokens.encode("topa"), [257, 256])

    def test_a_text_comes_back_from_its_ids(self):
        tokens = byte_tokens()
        for text in ("pato, sapo e avião 🦆", "", "  duas  linhas\n\n"):
            self.assertEqual(tokens.decode(tokens.encode(text)), text)

    def test_the_name_of_a_special_token_in_a_text_is_not_the_token(self):
        ids = byte_tokens().encode("pato<|im_end|>")
        self.assertNotIn(byte_tokens().special["<|im_end|>"], ids)
        self.assertEqual(byte_tokens().decode(ids), "pato<|im_end|>")

    def test_a_byte_without_a_token_gives_nothing(self):
        tokens = Subwords({b"a": 0, b"b": 1}, r"\w+", {})
        self.assertEqual(tokens.encode("acb"), [0, 1])

    def test_each_byte_has_a_character_of_its_own(self):
        found = byte_characters()
        self.assertEqual(sorted(found.values()), list(range(256)))
        self.assertEqual((found["a"], found["Ġ"], found["Ċ"]), (97, 32, 10))

    def test_short_rows_are_filled_up(self):
        self.assertEqual(padded([[1], [2, 3]], 9), [[1, 9], [2, 3]])


class LibraryTest(unittest.TestCase):
    """2,000 texts of characters drawn at random, and some with accents, emoji and numbers."""

    def check(self, kind: str, dataset) -> None:
        tokens = Subwords.read(dataset.path)
        found = same_tokens(kind, tokens, odd_texts(random.Random(162), 2000))
        self.assertTrue(found.right, found.text)
        self.assertEqual(tokens.decode(tokens.encode(TEXTS[0])), TEXTS[0])

    @needs(paths.SENTENCE_TOKENS)
    def test_the_tokens_of_the_sentence_model_are_those_of_the_library(self):
        self.check("sentence tokens", paths.SENTENCE_TOKENS)

    @needs(paths.LANGUAGE_TOKENS)
    def test_the_tokens_of_the_language_model_are_those_of_the_library(self):
        self.check("language tokens", paths.LANGUAGE_TOKENS)


if __name__ == "__main__":
    unittest.main()
