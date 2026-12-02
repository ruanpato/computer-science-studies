"""A typed sentence becomes the words of the corpus."""

import unittest

from postag.data import load_sample
from postag.text import Splitter, written_words

SPLITTER = Splitter(load_sample().train)


class Written(unittest.TestCase):
    def test_punctuation_numbers_and_abbreviations(self) -> None:
        self.assertEqual(
            written_words("Às 12:30, o S.A. vendeu 1.000 bolos (R$ 4,50)..."),
            ["Às", "12:30", ",", "o", "S.A.", "vendeu", "1.000", "bolos"]
            + ["(", "R", "$", "4,50", ")", "..."],
        )

    def test_hyphens_and_apostrophes_stay_inside_the_word(self) -> None:
        self.assertEqual(
            written_words("O guarda-chuva d'água?"),
            ["O", "guarda-chuva", "d'água", "?"],
        )


class Split(unittest.TestCase):
    def test_contractions_are_undone_as_in_the_training_text(self) -> None:
        self.assertEqual(
            SPLITTER.words("Na lagoa da vila às seis"),
            ["Em", "a", "lagoa", "de", "a", "vila", "a", "as", "seis"],
        )
        self.assertEqual(SPLITTER.words("DA VILA"), ["DE", "A", "VILA"])

    def test_pronouns_joined_by_a_hyphen_are_separated(self) -> None:
        self.assertEqual(SPLITTER.words("vê-lo"), ["vê", "lo"])
        self.assertEqual(SPLITTER.words("Trata-se"), ["Trata", "se"])
        self.assertEqual(SPLITTER.words("guarda-chuva"), ["guarda-chuva"])

    def test_nothing_to_split_gives_no_word(self) -> None:
        self.assertEqual(SPLITTER.words("   "), [])


if __name__ == "__main__":
    unittest.main()
