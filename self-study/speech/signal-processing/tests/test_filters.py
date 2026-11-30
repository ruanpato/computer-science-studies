"""The difference equation, pre-emphasis, the RC and FIR filters and their responses."""

import unittest

import numpy as np
from scipy import signal as scipy_signal

from speech_signal import filters, fourier, spectral, synth

RNG = np.random.default_rng(3)


class DifferenceEquation(unittest.TestCase):
    def test_lfilter_matches_scipy_for_random_stable_filters(self) -> None:
        x = RNG.standard_normal(2000)
        for order in (1, 2, 4):
            with self.subTest(order=order):
                poles = 0.9 * RNG.uniform(-1, 1, order)
                a = np.poly(poles)
                b = RNG.standard_normal(order + 2)
                np.testing.assert_allclose(
                    filters.lfilter(b, a, x), scipy_signal.lfilter(b, a, x), atol=1e-10
                )

    def test_coefficients_are_divided_by_a0(self) -> None:
        x = RNG.standard_normal(50)
        np.testing.assert_allclose(
            filters.lfilter([2.0], [2.0, -1.0], x),
            filters.lfilter([1.0], [1.0, -0.5], x),
        )
        with self.assertRaises(ValueError):
            filters.lfilter([1.0], [0.0, 1.0], x)

    def test_the_impulse_response_of_a_one_pole_filter_is_geometric(self) -> None:
        impulse = np.zeros(8)
        impulse[0] = 1
        np.testing.assert_allclose(
            filters.lfilter([1.0], [1.0, -0.5], impulse), 0.5 ** np.arange(8)
        )


class Emphasis(unittest.TestCase):
    def test_pre_emphasis_and_its_inverse(self) -> None:
        x = RNG.standard_normal(500)
        y = filters.pre_emphasis(x, 0.95)
        self.assertEqual(y[0], x[0])
        np.testing.assert_allclose(y[1:], x[1:] - 0.95 * x[:-1])
        np.testing.assert_allclose(filters.de_emphasis(y, 0.95), x, atol=1e-12)

    def test_pre_emphasis_gain_from_minus_30_db_to_plus_6_db(self) -> None:
        self.assertAlmostEqual(
            filters.gain_db([1, -0.97], [1], 0, 16000), 20 * np.log10(0.03)
        )
        self.assertAlmostEqual(
            filters.gain_db([1, -0.97], [1], 8000, 16000), 20 * np.log10(1.97)
        )


class FirstOrder(unittest.TestCase):
    def test_rc_filters_pass_their_band_and_follow_the_formulas(self) -> None:
        rate = 16000
        b, a = filters.one_pole_low_pass(1000, rate)
        self.assertAlmostEqual(filters.gain_db(b, a, 0, rate), 0.0, places=12)
        self.assertLess(filters.gain_db(b, a, 7000, rate), -12)
        b, a = filters.one_pole_high_pass(1000, rate)
        self.assertLess(filters.gain_db(b, a, 20, rate), -30)
        beta = (1 / (2 * np.pi * 1000)) / (1 / (2 * np.pi * 1000) + 1 / rate)
        # At the Nyquist frequency z = -1: |H| = 2 beta / (1 + beta).
        self.assertAlmostEqual(
            filters.gain_db(b, a, rate / 2, rate), 20 * np.log10(2 * beta / (1 + beta))
        )

    def test_cutoffs_outside_the_band_are_refused(self) -> None:
        for cutoff in (0, -5, 8000, 9000):
            with (
                self.subTest(cutoff=cutoff),
                self.assertRaisesRegex(ValueError, "between 0 and 8000"),
            ):
                filters.one_pole_low_pass(cutoff, 16000)


class WindowedSinc(unittest.TestCase):
    def test_fir_matches_scipy_firwin(self) -> None:
        for taps, cutoff, window_name in (
            (31, 500, "hamming"),
            (101, 2000, "hamming"),
            (201, 200, "hann"),
        ):
            for kind, pass_zero in (("low", True), ("high", False)):
                with self.subTest(taps=taps, cutoff=cutoff, kind=kind):
                    np.testing.assert_allclose(
                        filters.fir(taps, cutoff, 16000, kind, window_name),
                        scipy_signal.firwin(
                            taps,
                            cutoff,
                            fs=16000,
                            pass_zero=pass_zero,
                            window=window_name,
                        ),
                        atol=1e-15,
                    )

    def test_fir_is_symmetric_with_unit_gain_in_its_pass_band(self) -> None:
        h = filters.fir(101, 1000, 16000)
        np.testing.assert_allclose(h, h[::-1])
        self.assertAlmostEqual(float(h.sum()), 1.0, places=14)
        high = filters.fir(101, 1000, 16000, "high")
        self.assertAlmostEqual(
            abs(filters.gain_db(high, [1], 8000, 16000)), 0.0, places=10
        )

    def test_a_high_pass_with_an_even_number_of_taps_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "odd number of taps"):
            filters.fir(100, 1000, 16000, "high")

    def test_the_low_pass_removes_a_tone_above_its_cutoff(self) -> None:
        rate = 16000
        x = synth.sine(300.0, 1.0, rate) + synth.sine(5000.0, 1.0, rate)
        y = filters.lfilter(filters.fir(201, 1500, rate), [1.0], x)[400:12400]
        spectrum = np.abs(fourier.rfft(y * spectral.window("hann", y.shape[0])))
        low, high = round(300 * y.shape[0] / rate), round(5000 * y.shape[0] / rate)
        self.assertGreater(20 * np.log10(spectrum[low] / spectrum[high]), 60)


class Response(unittest.TestCase):
    def test_frequency_response_matches_scipy_freqz(self) -> None:
        designs = [
            ([1.0, -0.97], [1.0]),
            filters.one_pole_low_pass(800, 16000),
            (filters.fir(1025, 1000, 16000), [1.0]),
        ]
        for b, a in designs:
            for points in (256, 512):
                w, response = filters.frequency_response(b, a, points)
                w_ref, ref = scipy_signal.freqz(b, a, points)
                np.testing.assert_allclose(w, w_ref, atol=1e-15)
                np.testing.assert_allclose(response, ref, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
