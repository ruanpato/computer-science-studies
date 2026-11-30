"""Windows, framing, the STFT and its inverse, and the decibel scale."""

import unittest

import numpy as np

from speech_signal import spectral, synth

RNG = np.random.default_rng(1)


class Windows(unittest.TestCase):
    def test_closed_values(self) -> None:
        np.testing.assert_allclose(
            spectral.window("hann", 4), [0, 0.5, 1, 0.5], atol=1e-15
        )
        np.testing.assert_allclose(
            spectral.window("hann", 5, periodic=False), [0, 0.5, 1, 0.5, 0], atol=1e-15
        )
        np.testing.assert_allclose(
            spectral.window("hamming", 3, periodic=False), [0.08, 1, 0.08], atol=1e-15
        )
        np.testing.assert_array_equal(spectral.window("rectangular", 3), [1, 1, 1])

    def test_periodic_hann_copies_a_quarter_apart_add_up_to_two(self) -> None:
        """The constant overlap-add property that makes the STFT invertible with hop n / 4."""
        n = 512
        w = spectral.window("hann", n)
        total = sum(np.roll(w, shift) for shift in range(0, n, n // 4))
        np.testing.assert_allclose(total, 2.0, atol=1e-12)

    def test_unknown_window_says_which_exist(self) -> None:
        with self.assertRaisesRegex(ValueError, "hann, hamming, rectangular"):
            spectral.window("blackman", 8)


class Framing(unittest.TestCase):
    def test_frames_are_slices_of_the_signal(self) -> None:
        x = np.arange(10.0)
        frames = spectral.frame(x, 4, 3)
        np.testing.assert_array_equal(
            frames, [[0, 1, 2, 3], [3, 4, 5, 6], [6, 7, 8, 9]]
        )
        self.assertEqual(
            spectral.frame(np.zeros(1000), 400, 160).shape,
            (1 + (1000 - 400) // 160, 400),
        )

    def test_a_signal_shorter_than_a_frame_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "shorter than one frame"):
            spectral.frame(np.zeros(10), 16, 4)


class ShortTimeTransform(unittest.TestCase):
    def test_shape_one_row_per_bin_and_one_column_per_hop(self) -> None:
        x = np.zeros(16000)
        self.assertEqual(spectral.stft(x, 512, 128).shape, (257, 1 + 16000 // 128))
        self.assertEqual(
            spectral.stft(x, 512, 128, center=False).shape,
            (257, 1 + (16000 - 512) // 128),
        )

    def test_sines_peak_at_the_expected_bin_in_every_frame(self) -> None:
        """A property over random whole bins: a sine of k * rate / n_fft Hz peaks at bin k in every inner frame."""
        rate, n_fft = 16000, 512
        for k in RNG.integers(3, 250, 12):
            with self.subTest(k=int(k)):
                x = synth.sine(k * rate / n_fft, 0.5, rate)
                power = spectral.power_spectrogram(x, n_fft=n_fft, hop=128)
                inner = power[:, 4:-4]
                self.assertTrue(np.all(np.argmax(inner, axis=0) == k))

    def test_a_sine_between_two_bins_peaks_at_the_nearer_one(self) -> None:
        rate, n_fft = 16000, 512
        x = synth.sine(1000.0 + 0.3 * rate / n_fft, 0.5, rate)  # bin 32.3
        power = spectral.power_spectrogram(x, n_fft=n_fft, hop=128)
        self.assertTrue(np.all(np.argmax(power[:, 4:-4], axis=0) == 32))

    def test_the_inverse_gives_back_random_signals_for_each_window_and_hop(
        self,
    ) -> None:
        x = RNG.standard_normal(3001)
        for name, n_fft, hop, win_length in (
            ("hann", 512, 128, None),
            ("hann", 256, 64, 200),
            ("hamming", 400, 100, None),
            ("rectangular", 128, 128, None),
            ("hann", 64, 1, None),
        ):
            with self.subTest(window=name, n_fft=n_fft, hop=hop):
                spectrum = spectral.stft(x, n_fft, hop, win_length, name)
                back = spectral.istft(
                    spectrum, hop, win_length, name, length=x.shape[0]
                )
                np.testing.assert_allclose(back, x, atol=1e-11)

    def test_the_uncentred_inverse_keeps_the_part_covered_by_frames(self) -> None:
        x = RNG.standard_normal(1024)
        back = spectral.istft(spectral.stft(x, 256, 64, center=False), 64, center=False)
        self.assertEqual(back.shape[0], 1024)
        np.testing.assert_allclose(back[1:], x[1:], atol=1e-11)


class Decibels(unittest.TestCase):
    def test_power_to_db(self) -> None:
        np.testing.assert_allclose(
            spectral.power_to_db(np.array([1.0, 10.0, 100.0]), top_db=None), [0, 10, 20]
        )
        np.testing.assert_allclose(
            spectral.power_to_db(np.array([0.0, 1.0]), top_db=None), [-100, 0]
        )
        np.testing.assert_allclose(
            spectral.power_to_db(np.array([1e-12, 1.0, 1e4]), top_db=80.0), [-40, 0, 40]
        )
        np.testing.assert_allclose(
            spectral.power_to_db(np.array([10.0]), ref=10.0), [0.0]
        )
        with self.assertRaises(ValueError):
            spectral.power_to_db(np.ones(2), top_db=-1)


if __name__ == "__main__":
    unittest.main()
