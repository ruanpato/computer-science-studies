"""morphy, the choice of a lemma and the readers of WordNet's files, on a lexicon written by hand."""

import tempfile
import unittest
from pathlib import Path

from newsprep.lexicon import (
    RULES,
    Candidate,
    Lemmatizer,
    Lexicon,
    best,
    parse_exceptions,
    parse_index,
    read_sample,
)
from newsprep.paths import SAMPLE_LEXICON

INDEX = """\
  1 This software and database is being provided to you, the LICENSEE, by Princeton
  2 University under the following license.
capybara n 1 2 @ #m 1 0 02367328
spring n 3 4 @ ~ %p + 3 5 15236475 04273064 13557858
spring v 2 1 @ 2 1 01970826 02015384
duck_soup n 1 1 @ 1 0 07186343
"""


def lexicon() -> Lexicon:
    lex = Lexicon("a pond lexicon")
    for lemma, pos, tagged in (
        ("duck", "n", 4),
        ("duck", "v", 2),
        ("goose", "n", 1),
        ("box", "n", 3),
        ("knife", "n", 2),
        ("lady", "n", 2),
        ("fisherman", "n", 1),
        ("waddle", "v", 1),
        ("hop", "v", 3),
        ("hope", "v", 5),
        ("hop", "n", 1),
        ("flies", "n", 0),
        ("fly", "n", 2),
        ("fly", "v", 6),
        ("wet", "a", 3),
        ("wide", "a", 3),
        ("pond", "n", 1),
    ):
        lex.add(lemma, pos, tagged)
    lex.exceptions["n"]["geese"] = ("goose",)
    lex.exceptions["v"]["flew"] = ("fly",)
    return lex


class Readers(unittest.TestCase):
    def test_index_lines_give_lemma_pos_and_tagged_senses(self) -> None:
        self.assertEqual(
            list(parse_index(INDEX.splitlines())),
            [
                ("capybara", "n", 0),
                ("spring", "n", 5),
                ("spring", "v", 1),
                ("duck_soup", "n", 0),
            ],
        )

    def test_exception_lines_give_each_form_its_bases(self) -> None:
        self.assertEqual(
            parse_exceptions(["geese goose", "axes ax axis", "", "lonely"]),
            {"geese": ("goose",), "axes": ("ax", "axis")},
        )

    def test_the_sample_lexicon_reads_lemmas_and_exceptions(self) -> None:
        lex = read_sample(SAMPLE_LEXICON)
        self.assertEqual(lex.size(), {"n": 64, "v": 45, "a": 12, "r": 5})
        self.assertEqual(lex.exceptions["n"]["mice"], ("mouse",))
        self.assertTrue(lex.has("spring", "n") and lex.has("spring", "v"))

    def test_a_bad_line_of_a_sample_lexicon_says_where_and_what(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.txt"
            path.write_text("lemma n duck 2\nlemma x duck 1\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "bad.txt:2: expected"):
                read_sample(path)


class Morphy(unittest.TestCase):
    def setUp(self) -> None:
        self.lex = lexicon()

    def test_rules_detach_suffixes_for_each_part_of_speech(self) -> None:
        self.assertEqual(self.lex.morphy("boxes", "n"), ["box"])
        self.assertEqual(self.lex.morphy("ladies", "n"), ["lady"])
        self.assertEqual(self.lex.morphy("fishermen", "n"), ["fisherman"])
        self.assertEqual(self.lex.morphy("waddled", "v"), ["waddle"])
        self.assertEqual(self.lex.morphy("wider", "a"), ["wide"])

    def test_a_rule_is_applied_once_not_repeated(self) -> None:
        # "-ves" -> "-f" gives "knif", which is not a lemma; morphy does not try again.
        self.assertEqual(self.lex.morphy("knives", "n"), [])

    def test_every_rule_that_fits_is_tried_in_order(self) -> None:
        self.assertEqual(self.lex.morphy("hoping", "v"), ["hope", "hop"])
        self.assertEqual(self.lex.morphy("hopped", "v"), [])
        self.assertEqual(self.lex.morphy("hops", "v"), ["hop"])

    def test_the_word_itself_comes_first_when_it_is_a_lemma(self) -> None:
        self.assertEqual(self.lex.morphy("flies", "n"), ["flies", "fly"])
        self.assertEqual(self.lex.morphy("duck", "n"), ["duck"])

    def test_an_exception_replaces_the_rules(self) -> None:
        self.assertEqual(self.lex.morphy("geese", "n"), ["goose"])
        self.assertEqual(self.lex.morphy("flew", "v"), ["fly"])
        self.assertEqual(self.lex.morphy("flew", "n"), [])

    def test_a_lemma_of_another_part_of_speech_is_not_found(self) -> None:
        self.assertEqual(self.lex.morphy("ponds", "v"), [])
        self.assertEqual(self.lex.morphy("wetter", "n"), [])

    def test_adverbs_have_no_rules(self) -> None:
        self.assertEqual(RULES["r"], ())

    def test_candidates_carry_how_they_were_found(self) -> None:
        self.assertEqual(
            self.lex.candidates("flies"),
            [
                Candidate("n", "flies", 0, "itself"),
                Candidate("n", "fly", 2, "rule"),
                Candidate("v", "fly", 6, "rule"),
            ],
        )


class Choice(unittest.TestCase):
    def setUp(self) -> None:
        self.lemmatizer = Lemmatizer(lexicon())

    def test_the_lemma_with_most_tagged_senses_wins(self) -> None:
        self.assertEqual(self.lemmatizer.lemma("flies"), "fly")
        self.assertEqual(
            self.lemmatizer.decide("flies").chosen, Candidate("v", "fly", 6, "rule")
        )

    def test_ties_go_to_noun_then_to_the_shorter_lemma(self) -> None:
        tie = [
            Candidate("v", "duck", 2, "rule"),
            Candidate("n", "ducking", 2, "itself"),
        ]
        self.assertEqual(best(tie), tie[1])
        same = [
            Candidate("n", "axis", 1, "exception"),
            Candidate("n", "ax", 1, "exception"),
        ]
        self.assertEqual(best(same), same[1])

    def test_an_unknown_word_is_kept(self) -> None:
        decision = self.lemmatizer.decide("quackery")
        self.assertEqual((decision.lemma, decision.candidates), ("quackery", ()))
        self.assertIn("kept as it is", decision.reason)

    def test_a_hyphenated_word_has_its_last_part_lemmatised(self) -> None:
        self.assertEqual(self.lemmatizer.lemma("pond-boxes"), "pond-box")
        self.assertEqual(self.lemmatizer.lemma("pond-quacks"), "pond-quacks")

    def test_the_reason_names_the_part_of_speech_and_the_source(self) -> None:
        self.assertEqual(
            self.lemmatizer.decide("geese").reason,
            "noun 'goose' (from the exception list), 1 tagged senses",
        )

    def test_the_cache_returns_the_same_lemma(self) -> None:
        self.assertEqual(self.lemmatizer.lemma("boxes"), self.lemmatizer.lemma("boxes"))


if __name__ == "__main__":
    unittest.main()
