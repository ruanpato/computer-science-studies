"""Normalisation and tokens, on short sentences written by hand with known answers."""

import unittest

from newsprep.text import Token, normalize, split_clitic, tokenize


def texts(sentence: str) -> list[str]:
    return [t.text for t in tokenize(normalize(sentence))]


def kinds(sentence: str) -> list[tuple[str, str]]:
    return [(t.text, t.kind) for t in tokenize(normalize(sentence))]


class Normalize(unittest.TestCase):
    def test_no_break_and_repeated_spaces_become_one_space(self) -> None:
        self.assertEqual(normalize("two\u00a0metres \n\t apart "), "two metres apart")

    def test_invisible_characters_and_soft_hyphens_are_removed(self) -> None:
        self.assertEqual(normalize("cap\u00adybara\u200b pond\ufe0f"), "capybara pond")

    def test_curly_quotes_become_straight_and_the_ellipsis_three_dots(self) -> None:
        self.assertEqual(
            normalize("\u2018Duck\u2019s\u2019 \u201cpond\u201d\u2026"),
            "'Duck's' \"pond\"...",
        )


class Tokens(unittest.TestCase):
    def test_words_punctuation_and_numbers(self) -> None:
        self.assertEqual(
            kinds("Sales rose 40% to 1,250 loaves."),
            [
                ("Sales", "word"),
                ("rose", "word"),
                ("40%", "number"),
                ("to", "word"),
                ("1,250", "number"),
                ("loaves", "word"),
                (".", "punct"),
            ],
        )

    def test_inner_hyphens_keep_a_word_whole(self) -> None:
        self.assertEqual(
            texts("A 19-year-old care-worker, covid-19 and N95 masks"),
            ["A", "19-year-old", "care-worker", ",", "covid-19", "and", "N95", "masks"],
        )

    def test_a_dash_between_spaces_is_punctuation(self) -> None:
        self.assertEqual(kinds("ducks - geese")[1], ("-", "punct"))

    def test_digits_alone_are_numbers_even_with_hyphens(self) -> None:
        self.assertEqual(kinds("24-7 and 2020")[0], ("24-7", "number"))
        self.assertEqual(kinds("24-7 and 2020")[2], ("2020", "number"))

    def test_capitals_make_acronyms_and_dotted_initials_lose_their_dots(self) -> None:
        self.assertEqual(
            kinds("WHO and the U.S. ordered PPE at 9 p.m. I think"),
            [
                ("WHO", "acronym"),
                ("and", "word"),
                ("the", "word"),
                ("US", "acronym"),
                ("ordered", "word"),
                ("PPE", "acronym"),
                ("at", "word"),
                ("9", "number"),
                ("p.m.", "abbreviation"),
                ("I", "word"),
                ("think", "word"),
            ],
        )

    def test_initials_at_the_end_of_a_compound_stay_in_it(self) -> None:
        self.assertEqual(
            kinds("the Canada-U.S. border and the EU-U.K. deal"),
            [
                ("the", "word"),
                ("Canada-US", "word"),
                ("border", "word"),
                ("and", "word"),
                ("the", "word"),
                ("EU-UK", "acronym"),
                ("deal", "word"),
            ],
        )

    def test_covid_in_capitals_is_one_acronym(self) -> None:
        self.assertEqual(kinds("COVID-19"), [("COVID-19", "acronym")])

    def test_urls_emails_and_handles_stay_whole(self) -> None:
        self.assertEqual(
            kinds(
                "See https://pond.example/a?b=1, write to quack@example.org or @MayorDuck."
            ),
            [
                ("See", "word"),
                ("https://pond.example/a?b=1", "url"),
                (",", "punct"),
                ("write", "word"),
                ("to", "word"),
                ("quack@example.org", "email"),
                ("or", "word"),
                ("@MayorDuck", "handle"),
                (".", "punct"),
            ],
        )

    def test_an_address_without_scheme_starts_with_www(self) -> None:
        self.assertEqual(kinds("at www.pond.example.")[1], ("www.pond.example", "url"))

    def test_letters_with_accents_are_letters(self) -> None:
        self.assertEqual(texts("Café Montréal"), ["Café", "Montréal"])


class Clitics(unittest.TestCase):
    def test_negative_contractions_split_before_nt(self) -> None:
        self.assertEqual(texts("ducks don't quack"), ["ducks", "do", "n't", "quack"])

    def test_irregular_negatives_get_their_verb_back(self) -> None:
        self.assertEqual(
            texts("can't won't Can't"), ["can", "n't", "will", "n't", "Can", "n't"]
        )

    def test_possessives_and_short_forms_split(self) -> None:
        self.assertEqual(
            texts("the Courier's editor said we're sure they'll come"),
            [
                "the",
                "Courier",
                "'s",
                "editor",
                "said",
                "we",
                "'re",
                "sure",
                "they",
                "'ll",
                "come",
            ],
        )

    def test_curly_apostrophes_split_like_straight_ones(self) -> None:
        self.assertEqual(texts("Canada\u2019s"), texts("Canada's"))

    def test_an_apostrophe_inside_a_name_is_not_a_clitic(self) -> None:
        self.assertEqual(split_clitic("O'Neill"), [Token("O'Neill", "word")])

    def test_a_trailing_apostrophe_is_punctuation(self) -> None:
        self.assertEqual(
            kinds("the nurses' masks")[1:3], [("nurses", "word"), ("'", "punct")]
        )

    def test_the_kind_of_each_part(self) -> None:
        self.assertEqual(
            kinds("CEO's"),
            [("CEO", "acronym"), ("'s", "clitic")],
        )


if __name__ == "__main__":
    unittest.main()
