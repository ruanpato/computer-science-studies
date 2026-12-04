import unittest

import context  # noqa: F401
import numpy as np

from keyword_spotting import sets, whistles
from keyword_spotting.clips import (
    LENGTH,
    SILENCE,
    Clip,
    Task,
    fit,
    speakers,
    split_speakers,
)


class ClipTest(unittest.TestCase):
    def test_any_word_that_is_not_a_command_is_unknown(self):
        task = Task(("yes", "no"))
        self.assertEqual(task.classes, ("yes", "no", "unknown", "silence"))
        words = ["no", "yes", "bed", SILENCE, "cat"]
        self.assertEqual([task.label(w) for w in words], [1, 0, 2, 3, 2])

    def test_a_short_sound_is_centred_between_zeros(self):
        found = fit(np.ones(101))
        self.assertEqual((found.shape[0], int(found.sum())), (LENGTH, 101))
        first = int(np.flatnonzero(found)[0])
        self.assertEqual(first, (LENGTH - 101) // 2)

    def test_a_long_sound_keeps_its_loudest_second(self):
        rng = np.random.default_rng(3)
        for _ in range(5):
            extra = int(rng.integers(1, 2000))
            samples = rng.normal(size=LENGTH + extra) * rng.uniform(0, 1)
            samples[extra // 2 : extra // 2 + LENGTH] *= 2
            squares = samples.astype("f4").astype("f8") ** 2
            energies = [squares[s : s + LENGTH].sum() for s in range(extra + 1)]
            found = np.sum(fit(samples).astype("f8") ** 2)
            self.assertAlmostEqual(found, max(energies), places=6)

    def test_the_split_shares_no_speaker_and_loses_no_clip(self):
        clips = whistles.neighbourhood(range(20), 1)
        for seed in range(10):
            first, second = split_speakers(clips, 0.25, seed)
            self.assertFalse(speakers(first) & speakers(second))
            self.assertEqual(len(speakers(second)), 5)
            self.assertEqual(
                sorted(c.name for c in first + second), sorted(c.name for c in clips)
            )
            self.assertTrue(any(c.word == SILENCE for c in second))

    def test_the_same_speaker_on_two_sides_is_refused(self):
        one = [Clip("a", "yes", "ana", np.zeros(LENGTH))]
        with self.assertRaisesRegex(ValueError, "same speaker"):
            sets.Sets("x", Task(("yes",)), one, [], one, [], [])

    def test_nobody_of_the_whistled_test_is_in_the_training(self):
        chosen = sets.whistle_sets((4, 2, 4), 1)
        parts = [speakers(p) for p in (chosen.train, chosen.validation, chosen.test)]
        self.assertEqual([len(p) for p in parts], [4, 2, 4])
        self.assertEqual(len(set.union(*parts)), 10)


class WhistleTest(unittest.TestCase):
    def test_a_clip_is_the_same_whenever_it_is_made(self):
        one = whistles.whistle("owl", 3, 1)
        whistles.whistle("coffee", 8)
        again = whistles.whistle("owl", 3, 1)
        np.testing.assert_array_equal(one.samples, again.samples)
        other = whistles.whistle("owl", 3, 2)
        self.assertGreater(np.abs(one.samples - other.samples).max(), 0.01)

    def test_the_kettle_whistles_at_2000_hz(self):
        sound = whistles.melody(whistles.MELODIES["kettle"], 1.0, 1.0, (0.0, 0.0))
        spectrum = np.abs(np.fft.rfft(sound))
        self.assertAlmostEqual(np.argmax(spectrum) / sound.shape[0] * 16000, 2000, 0)

    def test_every_whistle_fits_in_a_second_and_never_clips(self):
        for word in whistles.MELODIES:
            for person in range(60):
                samples = whistles.whistle(word, person).samples
                self.assertEqual(samples.shape, (LENGTH,))
                self.assertLess(np.abs(samples).max(), 1.0)


if __name__ == "__main__":
    unittest.main()
