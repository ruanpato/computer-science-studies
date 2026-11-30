"""Tokenisation, sentence splitting and the readers of plain text and CoNLL-U."""

import tempfile
import unittest
from pathlib import Path

from ngram.text import (
    conllu_sentences,
    letters,
    plain_text_sentences,
    read_sentences,
    split_sentences,
    tokenize,
)


class Tokenize(unittest.TestCase):
    def test_words_are_folded_to_lower_case(self) -> None:
        self.assertEqual(tokenize("O Pato QUINCAS"), ["o", "pato", "quincas"])

    def test_punctuation_signs_are_tokens_of_their_own(self) -> None:
        self.assertEqual(
            tokenize("Quem nada? Ninguém, ora!"),
            ["quem", "nada", "?", "ninguém", ",", "ora", "!"],
        )

    def test_hyphens_and_apostrophes_inside_a_word_keep_it_whole(self) -> None:
        self.assertEqual(
            tokenize("Disse-lhe que o guarda-chuva d'água é do pato."),
            ["disse-lhe", "que", "o", "guarda-chuva", "d'água", "é", "do", "pato", "."],
        )

    def test_numbers_keep_their_inner_dots_and_commas(self) -> None:
        self.assertEqual(
            tokenize("Custa 3,50 e pesa 1.000 g."),
            ["custa", "3,50", "e", "pesa", "1.000", "g", "."],
        )

    def test_a_dash_that_is_not_inside_a_word_is_punctuation(self) -> None:
        self.assertEqual(tokenize("pato - gato"), ["pato", "-", "gato"])

    def test_an_empty_line_has_no_token(self) -> None:
        self.assertEqual(tokenize("   "), [])


class Letters(unittest.TestCase):
    def test_a_sentence_becomes_its_characters_with_a_mark_between_tokens(self) -> None:
        self.assertEqual(
            letters(["o", "pato", "!"]), ["o", "_", "p", "a", "t", "o", "_", "!"]
        )


class Sentences(unittest.TestCase):
    def test_a_paragraph_is_cut_after_final_punctuation_before_a_capital(self) -> None:
        self.assertEqual(
            split_sentences("O pato nada. A pata corre! Quem ganha? Ninguém."),
            ["O pato nada.", "A pata corre!", "Quem ganha?", "Ninguém."],
        )

    def test_a_lower_case_word_after_a_dot_does_not_open_a_sentence(self) -> None:
        self.assertEqual(
            split_sentences("Custa 3 kg. e meio."), ["Custa 3 kg. e meio."]
        )

    def test_plain_text_skips_comments_and_joins_lines_of_a_paragraph(self) -> None:
        lines = ["# a comment", "O pato", "nada. A pata", "corre.", "", "Fim."]
        self.assertEqual(
            list(plain_text_sentences(lines)), ["O pato nada.", "A pata corre.", "Fim."]
        )

    def test_conllu_gives_the_text_comment_of_each_sentence(self) -> None:
        lines = [
            "# newdoc_id = x",
            "# text = O pato nada.",
            "# sent_id = x-1",
            "1\tO\to\tDET\t_\t_\t2\tdet\t_\t_",
            "",
            "# text = A pata corre.",
        ]
        self.assertEqual(
            list(conllu_sentences(lines)), ["O pato nada.", "A pata corre."]
        )

    def test_read_sentences_picks_the_reader_by_the_suffix(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            conllu = Path(folder, "tiny.conllu")
            conllu.write_text("# text = O Pato nada.\n1\tO\n\n", encoding="utf-8")
            plain = Path(folder, "tiny.txt")
            plain.write_text("O Pato nada. A pata corre.\n", encoding="utf-8")
            self.assertEqual(read_sentences(conllu), [["o", "pato", "nada", "."]])
            self.assertEqual(
                read_sentences(plain),
                [["o", "pato", "nada", "."], ["a", "pata", "corre", "."]],
            )


if __name__ == "__main__":
    unittest.main()
