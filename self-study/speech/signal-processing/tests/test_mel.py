"""The two mel scales at points with closed values, and the shape of the mel filter bank."""

import unittest

import numpy as np

from speech_signal import fourier, mel


class Scale(unittest.TestCase):
    def test_slaney_is_linear_below_1000_hz_and_logarithmic_above(self) -> None:
        np.testing.assert_allclose(
            mel.hz_to_mel([0, 200, 500, 1000]), [0, 3, 7.5, 15], atol=1e-14
        )
        # 6400 Hz is 1000 * 6.4, one step of ln(6.4) / 27, so 27 mels above 15.
        self.assertAlmostEqual(float(mel.hz_to_mel(6400)), 42.0, places=12)
        self.assertAlmostEqual(float(mel.hz_to_mel(1000 * 6.4**2)), 69.0, places=12)

    def test_htk_values(self) -> None:
        self.assertAlmostEqual(
            float(mel.hz_to_mel(700, htk=True)), 2595 * np.log10(2), places=10
        )
        self.assertAlmostEqual(float(mel.hz_to_mel(6300, htk=True)), 2595.0, places=10)
        self.assertAlmostEqual(float(mel.hz_to_mel(1000, htk=True)), 1000.0, delta=0.02)

    def test_each_scale_has_its_inverse(self) -> None:
        hz = np.linspace(0, 11025, 301)
        for htk in (False, True):
            np.testing.assert_allclose(
                mel.mel_to_hz(mel.hz_to_mel(hz, htk), htk), hz, atol=1e-9
            )

    def test_mel_frequencies_are_evenly_spaced_in_mels(self) -> None:
        hz = mel.mel_frequencies(10, 100, 7000)
        self.assertAlmostEqual(float(hz[0]), 100.0)
        self.assertAlmostEqual(float(hz[-1]), 7000.0)
        np.testing.assert_allclose(
            np.diff(mel.hz_to_mel(hz)), np.diff(mel.hz_to_mel(hz))[0]
        )


class FilterBank(unittest.TestCase):
    def test_shape_and_non_negative_weights(self) -> None:
        bank = mel.mel_filter_bank(16000, 512, 40)
        self.assertEqual(bank.shape, (40, 257))
        self.assertGreaterEqual(bank.min(), 0.0)
        self.assertTrue(np.all(bank.max(axis=1) > 0))

    def test_unnormalised_triangles_add_up_to_one_between_the_outer_centres(
        self,
    ) -> None:
        rate, n_fft, n_mels = 16000, 512, 26
        bank = mel.mel_filter_bank(rate, n_fft, n_mels, norm=None)
        edges = mel.mel_frequencies(n_mels + 2, 0, rate / 2)
        bins = fourier.frequencies(rate, n_fft)
        inside = (bins >= edges[1]) & (bins <= edges[-2])
        np.testing.assert_allclose(bank.sum(axis=0)[inside], 1.0, atol=1e-12)

    def test_a_triangle_peaks_at_one_where_a_bin_falls_on_its_centre(self) -> None:
        """With 8000 Hz and n_fft 8000 the bins are 1 Hz apart, so each peak is within 1 Hz of its centre."""
        bank = mel.mel_filter_bank(8000, 8000, 20, norm=None, htk=True)
        centres = mel.mel_frequencies(22, 0, 4000, htk=True)[1:-1]
        self.assertLessEqual(np.max(np.abs(np.argmax(bank, axis=1) - centres)), 1.0)
        self.assertTrue(np.all(bank.max(axis=1) > 0.99))

    def test_slaney_norm_divides_each_triangle_by_half_its_base(self) -> None:
        plain = mel.mel_filter_bank(16000, 512, 40, norm=None)
        scaled = mel.mel_filter_bank(16000, 512, 40)
        edges = mel.mel_frequencies(42, 0, 8000)
        np.testing.assert_allclose(
            scaled, plain * (2 / (edges[2:] - edges[:-2]))[:, None]
        )
        # Each normalised triangle has area 1 in Hz, so the sum of its weights times the bin width is near 1.
        areas = scaled.sum(axis=1) * 16000 / 512
        np.testing.assert_allclose(areas[15:], 1.0, atol=0.01)

    def test_fmin_and_fmax_limit_the_bank(self) -> None:
        bank = mel.mel_filter_bank(16000, 512, 20, fmin=300, fmax=3400)
        bins = fourier.frequencies(16000, 512)
        self.assertEqual(float(bank[:, (bins <= 300) | (bins >= 3400)].max()), 0.0)

    def test_bad_ranges_are_refused(self) -> None:
        for options in (
            {"fmin": 500, "fmax": 400},
            {"fmax": 9000},
            {"n_mels": 0},
            {"norm": "area"},
        ):
            with self.subTest(**options), self.assertRaises(ValueError):
                mel.mel_filter_bank(16000, 512, **options)


if __name__ == "__main__":
    unittest.main()
