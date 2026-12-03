"""The spelling of numbers and the normalisation levels, rule by rule."""

import random
import re
import unittest

from recognition import normalise, numbers_pt
from recognition.normalise import ACCENTS, LEVELS, NUMBERS, PLAIN, RAW


def parse(words: str) -> int:
    """The number that a spelled number means: the inverse of numbers_pt.cardinal, written apart from it."""
    values = {word: n for n, word in enumerate(numbers_pt.UNITS)}
    values |= {word: 10 * n for n, word in enumerate(numbers_pt.TENS) if n > 1}
    values |= {word: 100 * n for n, word in enumerate(numbers_pt.HUNDREDS) if n}
    values["cem"] = 100
    scales = {"mil": 10**3, "milhão": 10**6, "milhões": 10**6}
    scales |= {"bilhão": 10**9, "bilhões": 10**9}
    total = group = 0
    for word in words.split():
        if word in scales:
            total += max(group, 1) * scales[word]
            group = 0
        elif word != "e":
            group += values[word]
    return total + group


class Numbers(unittest.TestCase):
    def test_numbers_written_by_hand(self) -> None:
        expected = {
            0: "zero",
            14: "quatorze",
            21: "vinte e um",
            100: "cem",
            101: "cento e um",
            365: "trezentos e sessenta e cinco",
            1000: "mil",
            1001: "mil e um",
            1100: "mil e cem",
            1200: "mil e duzentos",
            1230: "mil duzentos e trinta",
            1789: "mil setecentos e oitenta e nove",
            2026: "dois mil e vinte e seis",
            400_000: "quatrocentos mil",
            1_000_000: "um milhão",
            2_500_000: "dois milhões e quinhentos mil",
            3_000_000_007: "três bilhões e sete",
        }
        for n, words in expected.items():
            with self.subTest(n=n):
                self.assertEqual(numbers_pt.cardinal(n), words)

    def test_each_spelling_means_its_number(self) -> None:
        """Every number up to 9999 and 2000 larger ones are read back by a parser that shares no rule."""
        source = random.Random(5)
        larger = [source.randrange(10 ** source.randrange(5, 13)) for _ in range(2000)]
        for n in [*range(10_000), *larger]:
            self.assertEqual(parse(numbers_pt.cardinal(n)), n)

    def test_ordinals(self) -> None:
        self.assertEqual(numbers_pt.ordinal(1), "primeiro")
        self.assertEqual(numbers_pt.ordinal(10), "décimo")
        self.assertEqual(numbers_pt.ordinal(23, feminine=True), "vigésima terceira")

    def test_numbers_outside_the_limits_are_refused(self) -> None:
        for n in (-1, numbers_pt.LIMIT):
            self.assertRaises(ValueError, numbers_pt.cardinal, n)
        for n in (0, 100):
            self.assertRaises(ValueError, numbers_pt.ordinal, n)


class Rules(unittest.TestCase):
    def check(self, level: str, pairs: dict[str, str]) -> None:
        for text, expected in pairs.items():
            with self.subTest(text=text):
                self.assertEqual(normalise.normalise(text, level), expected)

    def test_raw_only_joins_white_space(self) -> None:
        self.check(RAW, {"  Olá,\tDona  Zuleica! ": "Olá, Dona Zuleica!"})

    def test_plain_drops_case_and_punctuation(self) -> None:
        """Hyphens and apostrophes split words: a transcript may write either form."""
        self.check(
            PLAIN,
            {
                "Olá, Dona Zuleica!": "olá dona zuleica",
                "O guarda-chuva d'água…": "o guarda chuva d água",
                "“Vê-lo” — disse ele (baixinho).": "vê lo disse ele baixinho",
                "Às 10": "às 10",
            },
        )

    def test_numbers_are_spelled_out(self) -> None:
        self.check(
            NUMBERS,
            {
                "Em 1789, 21 a 20.": "em mil setecentos e oitenta e nove vinte e um a vinte",
                "400.000 casos": "quatrocentos mil casos",
                "800 mil": "oitocentos mil",
                "1.500": "mil e quinhentos",
                "3,14": "três vírgula quatorze",
                "2,05": "dois vírgula zero cinco",
                "10%": "dez por cento",
                "1 km e 5 km": "um quilômetro e cinco quilômetros",
                "4.892m": "quatro mil oitocentos e noventa e dois metros",
                "20 °C a 90 km/h": "vinte graus celsius a noventa quilômetros por hora",
                "R$ 1 e R$ 2,50": "um real e dois reais e cinquenta centavos",
                "US$ 30 mil": "trinta dólares mil",
                "o 1º e a 2ª": "o primeiro e a segunda",
                "007": "zero zero sete",
                "5 mãos e 5 maçãs": "cinco mãos e cinco maçãs",
                "F1": "f um",
            },
        )

    def test_the_gender_of_a_number_does_not_count(self) -> None:
        """A digit has no gender, so "duas" and "dois" are the same on both sides."""
        self.check(
            NUMBERS,
            {
                "2 galinhas": "dois galinhas",
                "duas galinhas": "dois galinhas",
                "Duzentas e catorze": "duzentos e quatorze",
            },
        )

    def test_accents_are_folded_only_at_the_last_level(self) -> None:
        self.check(NUMBERS, {"A avó do avô": "a avó do avô"})
        self.check(ACCENTS, {"A avó do avô; ação": "a avo do avo acao"})

    def test_both_unicode_forms_are_the_same_text(self) -> None:
        """An accent typed as a separate character is joined to its letter at every level."""
        for level in LEVELS:
            self.assertEqual(
                normalise.normalise("ac\u0327a\u0303o", level),
                normalise.normalise("ação", level),
            )

    def test_a_normalised_text_stays_as_it_is(self) -> None:
        """Normalising twice gives what normalising once gave."""
        text = "Às 7, Dona Zuleica (87 anos) pagou R$ 3,20 no 2º café: 15% a mais!"
        for level in LEVELS:
            once = normalise.normalise(text, level)
            self.assertEqual(normalise.normalise(once, level), once)
            if level in (NUMBERS, ACCENTS):
                self.assertIsNone(re.search(r"\d", once))

    def test_an_unknown_level_is_refused(self) -> None:
        self.assertRaises(ValueError, normalise.normalise, "oi", "magic")


if __name__ == "__main__":
    unittest.main()
