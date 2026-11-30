"""The DFT and the radix-2 FFT: against NumPy, and by the properties every DFT has."""

import unittest

import numpy as np

from speech_signal import fourier

RNG = np.random.default_rng(2026)


class Transform(unittest.TestCase):
    def test_the_fft_matches_numpy_for_powers_of_two_and_other_lengths(self) -> None:
        for n in (1, 2, 4, 8, 64, 512, 2048, 3, 5, 12, 63, 65, 100, 400, 1001):
            with self.subTest(n=n):
                x = RNG.standard_normal((3, n)) + 1j * RNG.standard_normal((3, n))
                want = np.fft.fft(x)
                self.assertLessEqual(
                    np.max(np.abs(fourier.fft(x) - want)),
                    1e-12 * max(1.0, np.abs(want).max()),
                )

    def test_the_definition_and_the_fast_algorithms_agree(self) -> None:
        x = RNG.standard_normal(256)
        np.testing.assert_allclose(fourier.dft(x), fourier.fft(x), atol=1e-10)
        for n in (2, 3, 7, 65, 100, 257, 1000):
            with self.subTest(n=n):
                x = RNG.standard_normal((2, n))
                np.testing.assert_allclose(
                    fourier.bluestein(x), fourier.dft(x), atol=1e-10
                )

    def test_long_lengths_that_are_not_powers_of_two_stay_fast_and_exact(self) -> None:
        """12000 samples go through Bluestein's algorithm, not a 12000 x 12000 matrix."""
        x = RNG.standard_normal(12000)
        np.testing.assert_allclose(fourier.fft(x), np.fft.fft(x), atol=1e-9)

    def test_a_sine_on_a_whole_number_of_cycles_lights_only_its_bin(self) -> None:
        """k cycles in N samples put N/2 in bin k and nothing elsewhere: the magnitude spectrum of a sine."""
        n = 512
        for k in (1, 17, 64, 200, 255):
            with self.subTest(k=k):
                x = np.sin(2 * np.pi * k * np.arange(n) / n)
                magnitude = np.abs(fourier.rfft(x))
                self.assertEqual(int(np.argmax(magnitude)), k)
                self.assertAlmostEqual(magnitude[k], n / 2, places=9)
                self.assertLess(np.delete(magnitude, k).max(), 1e-10)

    def test_parseval_energy_is_the_same_in_time_and_in_frequency(self) -> None:
        for n in (128, 300):
            x = RNG.standard_normal(n)
            self.assertAlmostEqual(
                float(np.sum(x**2)),
                float(np.sum(np.abs(fourier.fft(x)) ** 2) / n),
                places=9,
            )

    def test_linearity_and_the_shift_theorem(self) -> None:
        n = 64
        x, y = RNG.standard_normal(n), RNG.standard_normal(n)
        np.testing.assert_allclose(
            fourier.fft(2 * x - 3 * y),
            2 * fourier.fft(x) - 3 * fourier.fft(y),
            atol=1e-12,
        )
        shift = 5
        k = np.arange(n)
        np.testing.assert_allclose(
            fourier.fft(np.roll(x, shift)),
            fourier.fft(x) * np.exp(-2j * np.pi * k * shift / n),
            atol=1e-12,
        )

    def test_the_inverses_give_the_signal_back(self) -> None:
        for n in (256, 255, 400, 401):
            with self.subTest(n=n):
                x = RNG.standard_normal(n)
                np.testing.assert_allclose(
                    fourier.ifft(fourier.fft(x)).real, x, atol=1e-12
                )
                np.testing.assert_allclose(
                    fourier.irfft(fourier.rfft(x), n), x, atol=1e-12
                )

    def test_rfft_pads_and_cuts_like_numpy(self) -> None:
        x = RNG.standard_normal(100)
        for n in (64, 128, 100):
            np.testing.assert_allclose(
                fourier.rfft(x, n), np.fft.rfft(x, n), atol=1e-11
            )

    def test_bin_frequencies(self) -> None:
        np.testing.assert_array_equal(
            fourier.frequencies(16000, 8), [0, 2000, 4000, 6000, 8000]
        )
        with self.assertRaises(ValueError):
            fourier.fft(np.zeros(0))


if __name__ == "__main__":
    unittest.main()
