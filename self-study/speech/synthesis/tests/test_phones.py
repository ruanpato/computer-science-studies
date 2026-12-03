"""The rules from spelling to phones, against words written by hand."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from synthesis import data, phones

# Written by hand; ' marks the stressed vowel.
WORDS = {
    "pato": "p 'a t u",
    "café": "k a f 'é",
    "chuva": "x 'u v a",
    "ninho": "n 'i nh u",
    "palha": "p 'a lh a",
    "carro": "k 'a h u",
    "caro": "k 'a r u",
    "rato": "h 'a t u",
    "massa": "m 'a s a",
    "mesa": "m 'e z a",
    "gelo": "zh 'e l u",
    "gato": "g 'a t u",
    "cebola": "s e b 'o l a",
    "tia": "tx 'i a",
    "dia": "dj 'i a",
    "leite": "l 'e j tx i",
    "quero": "k 'e r u",
    "quatro": "k w 'a t r u",
    "guerra": "g 'e h a",
    "água": "'a g w a",
    "pão": "p 'ã w",
    "campo": "k 'ã p u",
    "bem": "b 'ẽ j",
    "sol": "s 'o w",
    "xícara": "x 'i k a r a",
    "exame": "e z 'a m i",
    "nascer": "n a s 'e r",
    "homem": "'o m ẽ j",
    "jacaré": "zh a k a r 'é",
    "animal": "a n i m 'a w",
}


def written(word: str) -> str:
    return " ".join("'" * p.stressed + p.symbol for p in phones.word_phones(word))


class Rules(unittest.TestCase):
    def test_words_written_by_hand(self):
        """Digraphs, soft letters, nasal vowels, glides and stress, one example of each."""
        for word, expected in WORDS.items():
            with self.subTest(word=word):
                self.assertEqual(written(word), expected)

    def test_every_phone_is_in_the_inventory(self):
        """Any word of the sentences gives phones that the synthesiser has a target for."""
        for text in data.sentences():
            for word in phones.transcribe(text):
                self.assertLessEqual(set(word.symbols), set(phones.PHONES))

    def test_no_word_has_two_stresses(self):
        for text in data.sentences():
            for word in phones.transcribe(text):
                self.assertLessEqual(sum(p.stressed for p in word.phones), 1)

    def test_the_numbers_are_spelled(self):
        """Digits are read as words, so both texts sound the same."""
        self.assertEqual(phones.transcribe("2 patos"), phones.transcribe("dois patos"))

    def test_punctuation_is_a_pause(self):
        pauses = [w.pause for w in phones.transcribe("Faltou luz, e a coruja leu.")]
        self.assertEqual(pauses, ["", ",", "", "", "", "."])

    def test_a_final_s_before_a_vowel_is_voiced(self):
        """ "mais alto" has the "z" of "casa", and the comma brings the "s" back."""
        self.assertEqual(phones.transcribe("mais alto")[0].symbols[-1], "z")
        self.assertEqual(phones.transcribe("mais pato")[0].symbols[-1], "s")
        self.assertEqual(phones.transcribe("mais, alto")[0].symbols[-1], "s")

    def test_a_text_without_letters_has_no_words(self):
        self.assertEqual(phones.transcribe("?! ..."), [])


if __name__ == "__main__":
    unittest.main()
