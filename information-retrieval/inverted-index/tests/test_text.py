"""Normalisation and tokens, on sentences written by hand."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ptindex.analysis import Analyzer
from ptindex.text import fold_accents, normalize, split_piece, tokenize


def words(text: str) -> list[str]:
    return [token.text for token in tokenize(normalize(text))]


def pairs(text: str) -> list[tuple[str, bool]]:
    return [(token.text, token.clitic) for token in tokenize(normalize(text))]


class Normalisation(unittest.TestCase):
    def test_a_letter_and_a_combining_accent_become_one_letter(self):
        self.assertEqual(
            normalize("licitac\N{COMBINING CEDILLA}a\N{COMBINING TILDE}o"), "licitação"
        )

    def test_invisible_characters_go_and_marks_become_plain(self):
        self.assertEqual(
            normalize("ca\N{SOFT HYPHEN}pi\N{ZERO WIDTH SPACE}vara"), "capivara"
        )
        self.assertEqual(
            normalize(
                "guarda\N{NON-BREAKING HYPHEN}chuva d\N{RIGHT SINGLE QUOTATION MARK}água"
            ),
            "guarda-chuva d'água",
        )

    def test_ordinals_become_letters(self):
        self.assertEqual(words("art. 1º, 2ª faixa"), ["art", "1o", "2a", "faixa"])

    def test_accents_are_folded_only_when_asked(self):
        self.assertEqual(words("Ação é ÓTIMA"), ["ação", "é", "ótima"])
        self.assertEqual(fold_accents("ação pingüim às três"), "acao pinguim as tres")


class Tokens(unittest.TestCase):
    def test_a_whole_sentence(self):
        self.assertEqual(
            words("A capivara, calmíssima, comeu 2 pastéis (de vento)!"),
            ["a", "capivara", "calmíssima", "comeu", "2", "pastéis", "de", "vento"],
        )

    def test_compound_words_are_cut_at_the_hyphen(self):
        self.assertEqual(words("guarda-chuva"), ["guarda", "chuva"])
        self.assertEqual(pairs("pé-de-moleque")[1], ("de", False))

    def test_a_pronoun_after_the_verb_is_a_clitic(self):
        self.assertEqual(pairs("pregou-se"), [("pregou", False), ("se", True)])
        self.assertEqual(pairs("dar-lhes"), [("dar", False), ("lhes", True)])

    def test_the_verb_gets_back_the_r_it_lost_before_the_pronoun(self):
        for written, verb in {
            "comprá-los": "comprar",
            "fazê-la": "fazer",
            "pô-lo": "por",
            "abri-las": "abrir",
            "construí-lo": "construir",
        }.items():
            with self.subTest(written):
                self.assertEqual(words(written)[0], verb)

    def test_a_pronoun_inside_the_verb_gives_the_ending_back(self):
        for written, verb in {
            "far-se-á": "fará",
            "dir-lhe-emos": "diremos",
            "tapá-lo-ão": "taparão",
            "aplicar-se-ia": "aplicaria",
        }.items():
            with self.subTest(written):
                tokens = pairs(written)
                self.assertEqual(tokens[0], (verb, False))
                self.assertEqual([clitic for _, clitic in tokens], [False, True])

    def test_an_elided_preposition_is_a_word(self):
        self.assertEqual(words("caixa d'água"), ["caixa", "de", "água"])

    def test_numbers(self):
        self.assertEqual(words("Lei 8.666/93"), ["lei", "8666", "93"])
        self.assertEqual(words("R$ 1.250,75 ou US$ 3"), ["1250,75", "ou", "3"])
        self.assertEqual(
            words("em 21/10/69, às 17h"), ["em", "21", "10", "69", "às", "17h"]
        )
        self.assertEqual(
            words("item 9.2 e 10.4567"), ["item", "9", "2", "e", "10", "4567"]
        )

    def test_the_place_of_each_token_is_kept(self):
        text = normalize("O guarda-chuva far-se-á d'água, por 1.042 reais.")
        shown = [text[token.start : token.end] for token in tokenize(text)]
        self.assertEqual(
            shown,
            [
                "O",
                "guarda",
                "chuva",
                "far-se-á",
                "se",
                "d'",
                "água",
                "por",
                "1.042",
                "reais",
            ],
        )

    def test_no_text_makes_no_token(self):
        self.assertEqual(words(""), [])
        self.assertEqual(words(" -- ... $$ § "), [])

    def test_the_tokens_of_a_piece_do_not_depend_on_its_neighbours(self):
        text = normalize("Tapá-lo-ão, e 1.042 d'água; R$ 2,50 no guarda-chuva")
        analyzer = Analyzer()
        joined = [t for piece in analyzer.pieces(text) for t, *_ in split_piece(piece)]
        self.assertEqual(joined, words(text))


if __name__ == "__main__":
    unittest.main()
