"""Pitch by autocorrelation on sounds whose pitch is known."""

import unittest

import numpy as np

from speech_signal import pitch, synth

RNG = np.random.default_rng(116)


class Autocorrelation(unittest.TestCase):
    def test_matches_numpy_correlate(self) -> None:
        for n in (1, 7, 64, 333):
            x = RNG.standard_normal(n)
            np.testing.assert_allclose(
                pitch.autocorrelation(x),
                np.correlate(x, x, mode="full")[n - 1 :],
                atol=1e-10,
            )

    def test_works_on_a_stack_of_frames(self) -> None:
        frames = RNG.standard_normal((4, 100))
        stacked = pitch.autocorrelation(frames)
        for row, frame in zip(stacked, frames, strict=True):
            np.testing.assert_allclose(row, pitch.autocorrelation(frame), atol=1e-12)


class Estimate(unittest.TestCase):
    def test_sines_across_the_range(self) -> None:
        for f0 in (70.0, 98.0, 147.5, 220.0, 310.0, 390.0):
            with self.subTest(f0=f0):
                found = pitch.estimate(synth.sine(f0, 0.5), synth.RATE)
                self.assertTrue(found.voiced.all())
                self.assertLess(abs(found.median() - f0) / f0, 0.005)

    def test_a_vowel_is_not_taken_for_its_octave(self) -> None:
        """Bip-Bop's 'aah' at 100 Hz also repeats every 20 ms; the estimator still says 100, not 50."""
        found = pitch.estimate(synth.vowel(100.0, seconds=0.6), synth.RATE)
        self.assertAlmostEqual(found.median(), 100.0, delta=0.5)

    def test_noise_and_silence_are_unvoiced(self) -> None:
        self.assertFalse(pitch.estimate(synth.noise(), synth.RATE).voiced.any())
        silent = pitch.estimate(np.zeros(8000), synth.RATE)
        self.assertFalse(silent.voiced.any())
        self.assertEqual(silent.median(), 0.0)

    def test_frames_too_short_for_the_lowest_pitch_are_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "needs at least"):
            pitch.estimate(np.zeros(8000), 8000, fmin=50, frame_seconds=0.01)
        with self.assertRaises(ValueError):
            pitch.estimate(np.zeros(8000), 8000, fmin=300, fmax=200)


if __name__ == "__main__":
    unittest.main()
