"""The DCT, the MFCCs and their deltas."""

import unittest

import numpy as np
from scipy import fft as scipy_fft
from scipy import signal as scipy_signal

from speech_signal import features, mel, spectral, synth

RNG = np.random.default_rng(163)


class Cosine(unittest.TestCase):
    def test_the_dct_matrix_is_orthonormal_and_matches_scipy(self) -> None:
        for size in (1, 2, 13, 40, 128):
            with self.subTest(size=size):
                matrix = features.dct_matrix(size)
                np.testing.assert_allclose(matrix @ matrix.T, np.eye(size), atol=1e-12)
                values = RNG.standard_normal((size, 7))
                np.testing.assert_allclose(
                    features.dct(values),
                    scipy_fft.dct(values, type=2, norm="ortho", axis=0),
                    atol=1e-12,
                )

    def test_a_constant_has_only_c0(self) -> None:
        c = features.dct(np.full((40, 1), 3.0))
        self.assertAlmostEqual(float(c[0, 0]), 3.0 * np.sqrt(40), places=12)
        self.assertLess(np.abs(c[1:]).max(), 1e-12)


class Coefficients(unittest.TestCase):
    def test_every_stage_has_its_shape(self) -> None:
        x = synth.vowel(seconds=0.5)
        f = features.extract(x, 16000, n_mfcc=20, n_fft=400, hop=160, n_mels=26)
        frames = 1 + 8000 // 160
        self.assertEqual(f.spectrum.shape, (201, frames))
        self.assertEqual(f.mel.shape, (26, frames))
        self.assertEqual(f.mfcc.shape, (20, frames))
        self.assertEqual(f.frames, frames)

    def test_mfcc_is_the_composition_of_the_stages(self) -> None:
        x = synth.chirp(200, 4000, 0.4)
        bank = mel.mel_filter_bank(16000, 512, 40)
        power = spectral.power_spectrogram(x, n_fft=512, hop=128)
        expected = scipy_fft.dct(
            spectral.power_to_db(bank @ power), norm="ortho", axis=0
        )[:13]
        np.testing.assert_allclose(features.mfcc(x, 16000), expected, atol=1e-10)

    def test_pre_emphasis_option_filters_first(self) -> None:
        x = synth.vowel(seconds=0.3)
        from speech_signal.filters import pre_emphasis

        np.testing.assert_allclose(
            features.mfcc(x, 16000, emphasis=0.97),
            features.mfcc(pre_emphasis(x, 0.97), 16000),
            atol=1e-12,
        )

    def test_louder_by_a_factor_shifts_only_c0(self) -> None:
        """Scaling x by g adds 20 log10 g dB to every log mel energy, which the DCT puts in c0 alone."""
        x = synth.vowel(seconds=0.3)
        quiet = features.mfcc(x, 16000, top_db=None)
        loud = features.mfcc(4 * x, 16000, top_db=None)
        np.testing.assert_allclose(
            loud[0] - quiet[0], 20 * np.log10(4) * np.sqrt(40), atol=1e-9
        )
        np.testing.assert_allclose(loud[1:], quiet[1:], atol=1e-9)

    def test_more_coefficients_than_bands_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "41 coefficients from 40"):
            features.extract(np.zeros(1000), 16000, n_mfcc=41)


class Deltas(unittest.TestCase):
    def test_the_delta_of_a_line_is_its_slope_away_from_the_ends(self) -> None:
        line = np.vstack([2.5 * np.arange(30.0), -np.arange(30.0)])
        d = features.delta(line, width=2)
        np.testing.assert_allclose(d[:, 2:-2], [[2.5] * 26, [-1.0] * 26])

    def test_delta_matches_the_savitzky_golay_derivative(self) -> None:
        values = RNG.standard_normal((13, 50))
        for width in (1, 2, 4):
            with self.subTest(width=width):
                np.testing.assert_allclose(
                    features.delta(values, width),
                    scipy_signal.savgol_filter(
                        values, 2 * width + 1, 1, deriv=1, mode="nearest", axis=-1
                    ),
                    atol=1e-12,
                )


if __name__ == "__main__":
    unittest.main()
