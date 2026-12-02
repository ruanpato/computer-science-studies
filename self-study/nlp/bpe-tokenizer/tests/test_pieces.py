"""The text cut into pieces, without losing a character."""

import random
import unittest

from bpe.pieces import count_pieces, split_pieces


class Pieces(unittest.TestCase):
    def test_a_word_a_number_and_a_run_of_signs_take_the_space_before_them(
        self,
    ) -> None:
        self.assertEqual(
            split_pieces("O pato, 3 pães (duros)..."),
            ["O", " pato", ",", " 3", " pães", " (", "duros", ")..."],
        )

    def test_only_the_last_space_of_a_run_goes_to_the_word(self) -> None:
        self.assertEqual(split_pieces("a   b"), ["a", "  ", " b"])
        self.assertEqual(split_pieces("a \n b  "), ["a", " \n", " b", "  "])
        self.assertEqual(split_pieces("a\n\nb"), ["a", "\n", "\n", "b"])

    def test_combining_marks_stay_in_their_word(self) -> None:
        self.assertEqual(split_pieces("um pa\u0303o"), ["um", " pa\u0303o"])

    def test_the_pieces_side_by_side_are_the_text(self) -> None:
        """On 2,000 texts drawn from letters, marks, digits, signs, blanks, emoji and any other code point."""
        generator = random.Random(119)
        common = "aãç\u0303 b9½²_-.,!'\n\r\t \u00a0\u200d👩🏽🌾ß漢\u2028\x00"
        for _ in range(2000):
            text = "".join(
                generator.choice(common)
                if generator.random() < 0.9
                else chr(
                    generator.choice([0x370, 0xE000, 0x1F300])
                    + generator.randrange(256)
                )
                for _ in range(generator.randrange(30))
            )
            self.assertEqual("".join(split_pieces(text)), text)

    def test_count_pieces_counts_bytes(self) -> None:
        counts = count_pieces(["pão, pão", "pão"])
        self.assertEqual(counts, {"pão".encode(): 2, b",": 1, " pão".encode(): 1})


if __name__ == "__main__":
    unittest.main()
