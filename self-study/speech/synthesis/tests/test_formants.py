"""The sound of Bip-Bop, measured on the samples."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from synthesis import formants, phones
from synthesis.phones import Phone, Word


def spectrum(samples: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The power at each frequency of the middle third, where the phone is steady."""
    third = samples.size // 3
    middle = samples[third : 2 * third]
    power = np.abs(np.fft.rfft(middle * np.hanning(middle.size))) ** 2
    return np.fft.rfftfreq(middle.size, 1 / formants.RATE), power


def alone(symbol: str, count: int = 6) -> np.ndarray:
    return formants.synthesise([Word(tuple([Phone(symbol)] * count))])


def share(samples: np.ndarray, low: float, high: float) -> float:
    frequencies, power = spectrum(samples)
    return float(power[(frequencies >= low) & (frequencies < high)].sum() / power.sum())


class Sound(unittest.TestCase):
    def test_every_phone_has_a_target(self):
        self.assertEqual(set(formants.TARGETS), set(phones.PHONES))

    def test_the_vowels_have_their_first_formant(self):
        """The strongest harmonic of a vowel is the one next to its first formant."""
        for vowel in "aéo":
            with self.subTest(vowel=vowel):
                frequencies, power = spectrum(alone(vowel))
                expected = formants.TARGETS[vowel][0].formants[0]
                self.assertLess(abs(frequencies[np.argmax(power)] - expected), 130)

    def test_s_is_higher_than_x_and_both_than_a(self):
        """The hiss of "s" is above that of "ch", and a vowel has almost nothing up there."""
        self.assertGreater(share(alone("s"), 4500, 9000), 0.7)
        self.assertGreater(share(alone("x"), 2000, 4500), 0.6)
        self.assertLess(share(alone("a"), 4500, 9000), 0.01)

    def test_a_question_ends_higher(self):
        """The same word has a faster train of pulses at the end when it asks."""

        def pitches(mark: str) -> list[float]:
            words = phones.transcribe(f"Vila Marreca{mark}")
            return formants._targets(words)[1]

        self.assertGreater(pitches("?")[-2], 170)
        self.assertLess(pitches(".")[-2], 120)

    def test_the_samples_fit(self):
        """The same text gives the same samples, within full scale and without a constant part."""
        words = phones.transcribe("O bode comeu a ata da reunião.")
        first, second = formants.synthesise(words), formants.synthesise(words)
        np.testing.assert_array_equal(first, second)
        self.assertLessEqual(np.max(np.abs(first)), 0.9 + 1e-9)
        self.assertLess(abs(first.mean()), 0.01)

    def test_no_words_no_sound(self):
        self.assertEqual(formants.synthesise([]).size, 0)


if __name__ == "__main__":
    unittest.main()
