import importlib.util
import unittest
from dataclasses import replace

import context  # noqa: F401
import numpy as np

from keyword_spotting import whistles
from keyword_spotting.augment import coloured, copies, mix, moved, noisy, shift
from keyword_spotting.clips import RATE, SILENCE
from keyword_spotting.mfccs import Recipe, Scaler


class MfccTest(unittest.TestCase):
    def test_a_second_is_13_coefficients_in_51_frames(self):
        recipe = Recipe()
        self.assertEqual(recipe.shape, (13, 51))
        matrix = recipe.matrix(whistles.whistle("coffee", 1).samples)
        self.assertEqual(matrix.shape, recipe.shape)

    @unittest.skipUnless(importlib.util.find_spec("librosa"), "librosa is not here")
    def test_the_mfccs_of_this_recipe_are_those_of_librosa(self):
        import librosa

        recipe = Recipe()
        for word in ("coffee", "parrot"):
            samples = whistles.whistle(word, 2).samples.astype(np.float64)
            expected = librosa.feature.mfcc(
                y=samples,
                sr=RATE,
                n_mfcc=recipe.n_mfcc,
                n_fft=recipe.n_fft,
                hop_length=recipe.hop,
                n_mels=recipe.n_mels,
                fmin=recipe.fmin,
            )
            # librosa keeps its filter bank in single precision
            np.testing.assert_allclose(recipe.matrix(samples), expected, atol=1e-3)

    def test_the_training_set_has_mean_0_and_deviation_1_after_scaling(self):
        matrices = np.random.default_rng(1).normal(5, 3, (200, 4, 6))
        matrices[:, 0, 0] = 7  # a coefficient that never changes
        scaled = Scaler.of(matrices).apply(matrices)
        np.testing.assert_allclose(scaled.mean(axis=0), 0, atol=1e-9)
        np.testing.assert_allclose(scaled.std(axis=0).ravel()[1:], 1, atol=1e-9)
        self.assertTrue(np.all(np.isfinite(scaled)))

    def test_silence_without_a_single_sound_gives_finite_numbers(self):
        self.assertTrue(np.all(np.isfinite(Recipe().matrix(np.zeros(RATE)))))


class AugmentTest(unittest.TestCase):
    def test_a_shift_moves_the_sound_and_fills_with_zeros(self):
        x = np.arange(1.0, 6.0)
        np.testing.assert_array_equal(shift(x, 2), [0, 0, 1, 2, 3])
        np.testing.assert_array_equal(shift(x, -2), [3, 4, 5, 0, 0])
        np.testing.assert_array_equal(shift(x, 0), x)

    def test_the_noise_has_the_ratio_that_was_asked(self):
        x, noise = np.random.default_rng(5).normal(0, 0.2, (2, RATE)).astype("f4")
        for ratio in (-5.0, 0.0, 10.0, 20.0):
            added = mix(x, noise, ratio).astype("f8") - x
            found = 10 * np.log10(np.mean(x.astype("f8") ** 2) / np.mean(added**2))
            self.assertAlmostEqual(float(found), ratio, places=3)

    def test_the_power_of_a_coloured_noise_falls_with_its_slope(self):
        rng = np.random.default_rng(2)
        for slope in (0.0, 1.0, 2.0):
            noise = coloured(20, slope, rng)
            self.assertAlmostEqual(float(np.mean(noise.astype("f8") ** 2)), 1, places=3)
            power = np.abs(np.fft.rfft(noise)) ** 2
            low, high = (power[20 * f : 40 * f].mean() for f in (200, 1600))
            self.assertAlmostEqual(float(np.log(low / high) / np.log(8)), slope, 1)

    def test_silence_gets_no_noise_and_the_originals_do_not_change(self):
        clips = whistles.neighbourhood(range(2), 1)
        before = [c.samples.copy() for c in clips]
        noise = [np.random.default_rng(1).normal(size=3 * RATE)]
        changed = noisy(clips, noise, (0, 0), 1)
        for clip, was, now in zip(clips, before, changed, strict=True):
            np.testing.assert_array_equal(clip.samples, was)
            same = np.array_equal(now.samples, was)
            self.assertEqual(same, clip.word == SILENCE)
            self.assertEqual((now.word, now.speaker), (clip.word, clip.speaker))

    def test_copies_come_from_a_seed(self):
        clips = whistles.neighbourhood(range(2), 1)
        noise = [np.random.default_rng(1).normal(size=2 * RATE)]
        one, again, other = (list(copies(clips, noise, 2, seed)) for seed in (1, 1, 9))
        self.assertEqual([len(c) for c in one], [len(clips)] * 2)
        np.testing.assert_array_equal(one[1][3].samples, again[1][3].samples)
        self.assertFalse(np.array_equal(one[1][3].samples, other[1][3].samples))
        self.assertFalse(np.array_equal(one[0][3].samples, one[1][3].samples))

    def test_a_move_stays_within_its_limit(self):
        pulse = np.zeros(RATE, dtype="f4")
        pulse[RATE // 2] = 1
        clips = [replace(c, samples=pulse) for c in whistles.neighbourhood(range(3), 1)]
        places = [int(c.samples.argmax()) - RATE // 2 for c in moved(clips, 0.1, 4)]
        self.assertLessEqual(max(map(abs, places)), 1600)
        self.assertGreater(len(set(places)), 5)


if __name__ == "__main__":
    unittest.main()
