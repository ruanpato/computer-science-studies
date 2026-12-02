"""The cipher: keys, encryption and decryption, and the characters outside the alphabet."""

import random
import string
import unittest
from pathlib import Path

from coding.container import compress
from coding.substitution import (
    LATIN,
    PORTUGUESE,
    InvalidKey,
    Key,
    OutsideAlphabet,
    in_groups,
    outside,
    prepare,
    strip_accents,
)

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "pamonha-affair.txt"
KEYBOARD = "qwertyuiopasdfghjklzxcvbnm"


def random_text(source: random.Random) -> str:
    """Letters, accents, signs, emoji and characters whose capitals are odd, such as ß and the Kelvin sign."""
    pool = string.printable + "áãçéíóõúÁÃÇÉÍÓÕÚàÀßKİıſ—“”🦫̃"
    return "".join(source.choices(pool, k=source.randint(0, 200)))


class Keys(unittest.TestCase):
    def test_the_key_sits_under_the_alphabet(self):
        """With the rows of a keyboard as the key, a becomes q, b becomes w and c becomes e."""
        self.assertEqual(Key(KEYBOARD).encrypt("abc xyz"), "qwe bnm")
        self.assertEqual(Key(KEYBOARD.upper()), Key(KEYBOARD))

    def test_a_key_that_is_not_a_permutation_says_what_is_wrong(self):
        with self.assertRaisesRegex(InvalidKey, "lacks z and repeats a"):
            Key(LATIN[:-1] + "a")
        with self.assertRaisesRegex(
            InvalidKey, "lacks z and has, from outside the alphabet, 7"
        ):
            Key(LATIN[:-1] + "7")
        with self.assertRaisesRegex(InvalidKey, "lacks a b c"):
            Key("")

    def test_the_inverse_key_encrypts_what_the_key_decrypts(self):
        source = random.Random(3)
        for seed in range(50):
            key, text = Key.generate(seed), random_text(source)
            self.assertEqual(key.inverse().encrypt(text), key.decrypt(text))
            self.assertEqual(key.inverse().inverse(), key)

    def test_a_seed_always_gives_the_same_permutation(self):
        self.assertEqual(Key.generate(5), Key.generate(5))
        self.assertNotEqual(Key.generate(5), Key.generate(6))
        self.assertEqual(sorted(Key.generate().letters), sorted(LATIN))

    def test_every_letter_is_as_likely_in_the_first_place(self):
        """In 26,000 keys each letter comes first about 1,000 times; 5 standard deviations are 155."""
        firsts = [Key.generate(seed).letters[0] for seed in range(26_000)]
        for letter in LATIN:
            self.assertAlmostEqual(firsts.count(letter), 1000, delta=155)

    def test_a_keyword_comes_first_without_its_repeated_letters(self):
        self.assertEqual(
            Key.from_keyword("Pamonha").letters, "pamonhbcdefgijklqrstuvwxyz"
        )
        self.assertEqual(Key.from_keyword("fubá!").letters[:4], "fuba")
        self.assertEqual(Key.from_keyword("fubá", PORTUGUESE).letters[:4], "fubá")
        with self.assertRaisesRegex(ValueError, "no letter"):
            Key.from_keyword("123")

    def test_alphabets_that_cannot_work_are_refused(self):
        for alphabet in ("", "a", "aa", "ABC", "aß"):
            with self.assertRaises(ValueError):
                Key(alphabet, alphabet)


class Cipher(unittest.TestCase):
    def test_500_random_texts_come_back_in_both_alphabets(self):
        source = random.Random(1949)
        for seed in range(250):
            for alphabet in (LATIN, PORTUGUESE):
                key, text = Key.generate(seed, alphabet), random_text(source)
                self.assertEqual(key.decrypt(key.encrypt(text)), text)

    def test_case_spaces_and_signs_stay(self):
        self.assertEqual(Key(KEYBOARD).encrypt("Oi, Capivara! 7h"), "Go, Eqhocqkq! 7i")

    def test_the_empty_text(self):
        self.assertEqual(Key(KEYBOARD).encrypt(""), "")

    def test_encryption_keeps_the_counts_and_so_the_huffman_size(self):
        text = strip_accents(SAMPLE.read_text(encoding="utf-8"))
        for seed in range(20):
            cipher = Key.generate(seed).encrypt(text)
            self.assertEqual(
                sorted(map(text.count, set(text))),
                sorted(map(cipher.count, set(cipher))),
            )
            self.assertEqual(
                len(compress(cipher.encode())), len(compress(text.encode()))
            )


class OutsideTheAlphabet(unittest.TestCase):
    def test_accents_are_outside_the_latin_alphabet_and_inside_the_portuguese_one(self):
        self.assertEqual(outside("Pão às 7"), ["ã", " ", "à", "7"])
        self.assertEqual(outside("Pão às 7", PORTUGUESE), [" ", "7"])

    def test_stripping_the_accents(self):
        self.assertEqual(
            prepare("Não há pão às sete, coração.", accents="strip"),
            "Nao ha pao as sete, coracao.",
        )

    def test_dropping_leaves_only_letters(self):
        self.assertEqual(prepare("Pão às 7!", others="drop"), "Pos")

    def test_dropping_and_replacing_agree_on_what_a_letter_is(self):
        """The Kelvin sign and the dotted I become k and i in lower case, but the cipher does not replace them."""
        self.assertEqual(prepare("Kİk", others="drop"), "k")
        self.assertEqual(outside("Kİk"), ["K", "İ"])

    def test_rejecting_names_the_characters(self):
        self.assertEqual(prepare("abc", others="reject"), "abc")
        with self.assertRaisesRegex(OutsideAlphabet, "'ã' ' ' '7'$"):
            prepare("pão 7 7", others="reject")
        with self.assertRaisesRegex(OutsideAlphabet, "'8' and 2 more$"):
            prepare("1234567890", others="reject")

    def test_groups_of_five_capitals_hide_the_words(self):
        self.assertEqual(in_groups("ocasodapamonha"), "OCASO DAPAM ONHA")
        self.assertEqual(in_groups("a" * 12, 2, 3), "AA AA AA\nAA AA AA")
        self.assertEqual(in_groups(""), "")


if __name__ == "__main__":
    unittest.main()
