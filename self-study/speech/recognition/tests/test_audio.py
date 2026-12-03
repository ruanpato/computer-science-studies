"""The conversion to the common format, on sines whose spectrum is known."""

import io
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

from recognition import audio
from recognition.siblings import wav


def sine(frequency: float, rate: int, seconds: float = 1.0) -> np.ndarray:
    return 0.5 * np.sin(2 * np.pi * frequency * np.arange(int(rate * seconds)) / rate)


def strongest(found: audio.Audio) -> float:
    spectrum = np.abs(np.fft.rfft(found.floats * np.hanning(found.samples.size)))
    return float(np.argmax(spectrum)) * audio.RATE / found.samples.size


class Conversion(unittest.TestCase):
    def test_a_tone_keeps_its_pitch_and_its_level_at_every_rate(self) -> None:
        """A 440 Hz sine recorded at each usual rate is a 440 Hz sine of the same length at 16 kHz."""
        for rate in (8000, 11025, 16000, 22050, 24000, 44100, 48000):
            with self.subTest(rate=rate):
                found = audio.convert(sine(440, rate), rate)
                self.assertEqual(found.samples.dtype, np.int16)
                self.assertAlmostEqual(found.seconds, 1.0, places=3)
                self.assertAlmostEqual(strongest(found), 440, delta=1)
                middle = found.floats[2000:-2000]
                self.assertAlmostEqual(
                    float(np.sqrt(np.mean(middle**2))), 0.5 / 2**0.5, 2
                )

    def test_a_tone_above_8_khz_is_removed_and_not_folded(self) -> None:
        """At 16 kHz, 10 kHz would come back as 6 kHz without the filter; it ends 40 dB lower or more."""
        found = audio.convert(sine(10_000, 44_100), 44_100)
        self.assertLess(float(np.max(np.abs(found.floats[2000:-2000]))), 0.5 / 100)

    def test_the_channels_are_averaged(self) -> None:
        left = sine(440, audio.RATE)
        found = audio.convert(np.stack([left, -left], axis=1), audio.RATE)
        self.assertEqual(int(np.max(np.abs(found.samples))), 0)

    def test_16_bit_samples_at_16_khz_pass_unchanged(self) -> None:
        """A file already in the format is read to the same integers the standard library wrote."""
        samples = np.random.default_rng(0).integers(-32768, 32768, 4000, dtype=np.int16)
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(audio.RATE)
            file.writeframes(samples.astype("<i2").tobytes())
        found = audio.parse(buffer.getvalue())
        np.testing.assert_array_equal(found.samples, samples)
        np.testing.assert_array_equal((found.floats * 32768).astype(np.int16), samples)

    def test_loud_samples_are_clipped_and_do_not_wrap(self) -> None:
        found = audio.convert(np.array([2.0, -2.0, 1.0, -1.0]), audio.RATE)
        self.assertEqual(found.samples.tolist(), [32767, -32768, 32767, -32768])

    def test_a_file_on_disk_is_read(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = wav.write(Path(folder) / "tone.wav", 8000, sine(440, 8000))
            self.assertAlmostEqual(audio.read(path).seconds, 1.0, places=3)

    def test_wrong_files_are_refused_with_a_reason(self) -> None:
        with self.assertRaisesRegex(audio.AudioError, "not RIFF"):
            audio.parse(b"ID3 this is an MP3 file")
        with self.assertRaisesRegex(audio.AudioError, "no samples"):
            audio.parse(wav.encode(8000, np.zeros(0)))
        with self.assertRaisesRegex(audio.AudioError, "not numbers"):
            audio.convert(np.array([0.0, np.nan]), audio.RATE)


if __name__ == "__main__":
    unittest.main()
