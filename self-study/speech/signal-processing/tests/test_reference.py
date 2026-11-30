"""Every stage against SciPy, NumPy or a closed form, on synthetic signals, and against librosa when it is
installed: the comparison that `python -m speech_signal compare` prints."""

import unittest

import numpy as np

from speech_signal import compare, synth

SIGNALS = {
    "robot": synth.vowel(seconds=0.5),
    "slide whistle": synth.chirp(300, 3000, 0.5),
    "noise": synth.noise(0.5),
}


class AgainstSciPy(unittest.TestCase):
    def test_every_stage_agrees_on_each_synthetic_signal(self) -> None:
        for name, signal in SIGNALS.items():
            for parameters in (
                compare.Parameters(),
                compare.Parameters(n_fft=256, hop=80, n_mels=26),
            ):
                for row in compare.against_scipy(signal, synth.RATE, parameters):
                    with self.subTest(
                        signal=name, n_fft=parameters.n_fft, stage=row.stage
                    ):
                        self.assertTrue(
                            row.passed,
                            f"{row.difference} > {row.tolerance} * {row.scale}",
                        )

    def test_at_8000_hz_too(self) -> None:
        signal = synth.vowel(140.0, seconds=0.5, rate=8000)
        rows = compare.against_scipy(
            signal, 8000, compare.Parameters(n_fft=256, hop=64)
        )
        self.assertTrue(
            all(row.passed for row in rows), [row for row in rows if not row.passed]
        )

    def test_a_wrong_result_fails_its_row(self) -> None:
        row = compare._row(
            "stage", "reference", np.array([1.0, 2.0]), np.array([1.0, 2.1]), 1e-6
        )
        self.assertFalse(row.passed)
        self.assertFalse(
            compare._row("stage", "reference", np.zeros(2), np.zeros(3)).passed
        )


@unittest.skipUnless(compare.librosa_version(), "librosa is not installed")
class AgainstLibrosa(unittest.TestCase):
    def test_every_stage_agrees_with_librosa(self) -> None:
        for name, signal in SIGNALS.items():
            rows = compare.against_librosa(signal, synth.RATE)
            self.assertEqual(len(rows), 10)
            for row in rows:
                with self.subTest(signal=name, stage=row.stage):
                    self.assertTrue(
                        row.passed, f"{row.difference} > {row.tolerance} * {row.scale}"
                    )


if __name__ == "__main__":
    unittest.main()
