"""Encoding and decoding: the order of the merges, the round trip and the special tokens."""

import random
import unittest

from bpe.corpus import load_sample
from bpe.demo import HARD
from bpe.pieces import count_pieces
from bpe.tokenizer import END_OF_TEXT, Tokenizer
from bpe.train import merge_pair, train

SMALL = Tokenizer(train(count_pieces(["papa pata pato"]), 10))
SAMPLE = load_sample()
LEARNED = Tokenizer(train(count_pieces(SAMPLE.train), 10_000))


class ByHand(unittest.TestCase):
    def test_new_words_are_built_from_the_three_merges(self) -> None:
        """'pata papai': without a space before it, 'pata' starts with 'pa'; ' papai' is ' pa', 'pa' and 'i'."""
        ids = SMALL.encode("pata papai")
        self.assertEqual(ids, [256, ord("t"), ord("a"), 257, 256, ord("i")])

    def test_the_ids_are_the_bytes_then_the_merges_then_the_special_tokens(
        self,
    ) -> None:
        self.assertEqual(SMALL.size, 256 + 3 + 1)
        self.assertEqual(
            SMALL.tokens[255:], [b"\xff", b"pa", b" pa", b" pat", END_OF_TEXT.encode()]
        )
        self.assertEqual(SMALL.end_of_text, 259)

    def test_the_merge_learned_first_is_applied_first(self) -> None:
        """With b+c learned before a+b, 'abc' is a and bc, not ab and c."""
        tokenizer = Tokenizer([(98, 99), (97, 98)])
        self.assertEqual(tokenizer.encode("abc"), [97, 256])
        self.assertEqual(tokenizer.encode("ab"), [257])


class Encoding(unittest.TestCase):
    def test_it_is_the_same_as_replaying_every_merge_in_order(self) -> None:
        for piece in {p for text in SAMPLE.test for p in count_pieces([text])}:
            ids = list(piece)
            for i, pair in enumerate(LEARNED.merges):
                ids = merge_pair(ids, pair, 256 + i)
            self.assertEqual(LEARNED.encode_piece(piece), ids)

    def test_without_merges_the_ids_are_the_bytes(self) -> None:
        text = "pão 🦆"
        self.assertEqual(LEARNED.first(0).encode(text), list(text.encode()))

    def test_fewer_merges_are_the_start_of_the_same_list(self) -> None:
        pieces = count_pieces(SAMPLE.train)
        self.assertEqual(LEARNED.first(50).merges, Tokenizer(train(pieces, 50)).merges)
        with self.assertRaises(ValueError):
            LEARNED.first(len(LEARNED.merges) + 1)


class RoundTrip(unittest.TestCase):
    def assert_comes_back(self, text: str) -> None:
        for tokenizer in (SMALL, LEARNED):
            ids = tokenizer.encode(text)
            self.assertEqual(tokenizer.decode(ids, "strict"), text)

    def test_hard_texts(self) -> None:
        """Accents, combining marks, joined emoji, blanks, line ends, other alphabets, controls and nothing."""
        for name, text in HARD.items():
            with self.subTest(name):
                self.assert_comes_back(text)

    def test_the_held_out_text(self) -> None:
        self.assert_comes_back("\n".join(SAMPLE.test))

    def test_every_character_of_unicode(self) -> None:
        """One text with each of the 1,112,064 code points that UTF-8 can write, in order."""
        text = "".join(map(chr, [*range(0xD800), *range(0xE000, 0x110000)]))
        self.assertEqual(LEARNED.decode(LEARNED.encode(text), "strict"), text)

    def test_random_texts(self) -> None:
        generator = random.Random(119)
        letters = "pato ãõ\u0303\n👩🏽\u200d🌾🦆9."
        for _ in range(1000):
            self.assert_comes_back("".join(generator.choices(letters, k=20)))

    def test_one_long_piece(self) -> None:
        """A word of 20,000 letters, the same letter or two in turn, is one piece and still comes back."""
        self.assert_comes_back("a" * 20_000)
        self.assert_comes_back("pa" * 10_000)

    def test_half_a_surrogate_pair_is_not_text(self) -> None:
        with self.assertRaises(UnicodeEncodeError):
            LEARNED.encode("\ud83e")


class Decoding(unittest.TestCase):
    def test_a_cut_character_is_replaced_or_refused(self) -> None:
        ids = SMALL.encode("ã")
        self.assertEqual(len(ids), 2)
        self.assertEqual(SMALL.decode(ids[:1]), "\ufffd")
        with self.assertRaises(UnicodeDecodeError):
            SMALL.decode(ids[:1], "strict")
        self.assertEqual(SMALL.decode_bytes(ids[:1]), b"\xc3")

    def test_an_id_out_of_the_vocabulary_is_refused(self) -> None:
        for token in (-1, SMALL.size):
            with self.assertRaises(ValueError):
                SMALL.decode([token])


class SpecialTokens(unittest.TestCase):
    def test_the_name_in_a_text_is_text_unless_asked(self) -> None:
        text = f"pato{END_OF_TEXT}pata"
        plain, special = SMALL.encode(text), SMALL.encode(text, special=True)
        self.assertNotIn(SMALL.end_of_text, plain)
        self.assertEqual(
            special, [*SMALL.encode("pato"), SMALL.end_of_text, *SMALL.encode("pata")]
        )
        self.assertEqual(SMALL.decode(plain), text)
        self.assertEqual(SMALL.decode(special), text)

    def test_the_longest_name_wins(self) -> None:
        tokenizer = Tokenizer([], ("<fim>", "<fim><fim>"))
        self.assertEqual(tokenizer.encode("<fim><fim><fim>", special=True), [257, 256])

    def test_a_tokenizer_may_have_none(self) -> None:
        tokenizer = Tokenizer([], ())
        self.assertEqual(tokenizer.size, 256)
        self.assertEqual(tokenizer.encode("a", special=True), [97])

    def test_repeated_or_empty_names_are_refused(self) -> None:
        for names in (("a", "a"), ("",)):
            with self.assertRaises(ValueError):
                Tokenizer([], names)


class Merges(unittest.TestCase):
    def test_wrong_merges_are_refused(self) -> None:
        """A token that does not exist yet, the same pair twice, and the same string made in two ways."""
        for merges in (
            [(97, 256)],
            [(97, 98), (97, 98)],
            [(97, 98), (98, 99), (256, 99), (97, 257)],
        ):
            with self.assertRaises(ValueError):
                Tokenizer(merges)


if __name__ == "__main__":
    unittest.main()
