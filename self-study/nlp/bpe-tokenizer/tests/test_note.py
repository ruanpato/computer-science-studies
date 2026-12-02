"""The numbers of the concept note self-study/notes/subword-tokenization.md that the other tests do not have."""

import unittest

from bpe.pieces import count_pieces
from bpe.tokenizer import Tokenizer
from bpe.train import Merge, count_pairs, train

SMALL = Tokenizer(train(count_pieces(["papa pata pato"]), 10))


class Note(unittest.TestCase):
    def test_the_bytes_of_four_characters(self) -> None:
        written = {"a": "61", "ã": "c3 a3", "鴨": "e9 b4 a8", "🦆": "f0 9f a6 86"}
        for character, octets in written.items():
            self.assertEqual(character.encode().hex(" "), octets)
        self.assertEqual("ã".encode().hex(" "), "61 cc 83")

    def test_a_merge_inside_a_character(self) -> None:
        """In 'pão mão cão', the second byte of ã joins the o, and then the first byte joins both."""
        merges = train(count_pieces(["pão mão cão"]), 10)
        self.assertEqual(merges, [Merge(0xA3, 0x6F, 3), Merge(0xC3, 256, 3)])
        self.assertEqual(Tokenizer(merges).tokens[257], "ão".encode())

    def test_one_more_word_changes_the_first_merge(self) -> None:
        """With 'lã', which has no o after its ã, the two bytes of ã are joined first: 6 times against 5."""
        pieces = count_pieces(["pão mão cão chão não lã"])
        pairs = count_pairs(list(pieces.items()))
        self.assertEqual((pairs[0xC3, 0xA3], pairs[0xA3, 0x6F]), (6, 5))
        self.assertEqual(train(pieces, 1), [Merge(0xC3, 0xA3, 6)])

    def test_the_space_changes_the_tokens_of_a_word(self) -> None:
        self.assertEqual(SMALL.encode(" pato"), [258, 111])
        self.assertEqual(SMALL.encode("pato"), [256, 116, 111])

    def test_two_lists_of_ids_may_have_the_same_text(self) -> None:
        self.assertEqual(SMALL.decode([112, 97]), SMALL.decode([256]))


if __name__ == "__main__":
    unittest.main()
