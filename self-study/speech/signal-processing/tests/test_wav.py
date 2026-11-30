"""The WAV reader and writer, against the files that the standard library's wave module and SciPy write."""

import io
import struct
import unittest
import wave

import numpy as np
from scipy.io import wavfile

from speech_signal import wav

RNG = np.random.default_rng(75)


def stdlib_wav(width: int, channels: int, ints: np.ndarray, rate: int = 8000) -> bytes:
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as out:
        out.setnchannels(channels)
        out.setsampwidth(width)
        out.setframerate(rate)
        if width == 3:
            raw = b"".join(
                int(v).to_bytes(3, "little", signed=True) for v in ints.ravel()
            )
        else:
            dtype = {1: "u1", 2: "<i2", 4: "<i4"}[width]
            raw = ints.astype(dtype).tobytes()
        out.writeframes(raw)
    return buffer.getvalue()


class Reading(unittest.TestCase):
    def test_each_pcm_width_written_by_the_wave_module_reads_back_scaled(self) -> None:
        cases = {
            1: (RNG.integers(0, 256, (50, 1)), lambda v: (v - 128) / 128),
            2: (RNG.integers(-32768, 32768, (50, 2)), lambda v: v / 32768),
            3: (RNG.integers(-(1 << 23), 1 << 23, (50, 1)), lambda v: v / (1 << 23)),
            4: (RNG.integers(-(1 << 31), 1 << 31, (50, 2)), lambda v: v / (1 << 31)),
        }
        for width, (ints, scale) in cases.items():
            with self.subTest(bits=8 * width):
                read = wav.parse(stdlib_wav(width, ints.shape[1], ints))
                self.assertEqual(
                    (read.rate, read.bits, read.encoding), (8000, 8 * width, "pcm")
                )
                np.testing.assert_array_equal(
                    read.samples, scale(ints.astype(np.float64))
                )

    def test_extremes_of_16_bits_map_to_minus_one_and_just_below_one(self) -> None:
        read = wav.parse(stdlib_wav(2, 1, np.array([[-32768], [0], [32767]])))
        np.testing.assert_array_equal(read.mono(), [-1.0, 0.0, 32767 / 32768])

    def test_float32_and_24_bit_files_of_scipy_read_the_same_as_scipy(self) -> None:
        signal = 0.8 * np.sin(np.linspace(0, 20, 300))
        buffer = io.BytesIO()
        wavfile.write(buffer, 22050, signal.astype(np.float32))
        read = wav.parse(buffer.getvalue())
        self.assertEqual((read.rate, read.encoding, read.bits), (22050, "float", 32))
        np.testing.assert_array_equal(
            read.mono(), signal.astype(np.float32).astype(np.float64)
        )

        ints = RNG.integers(-(1 << 23), 1 << 23, 64)
        data = stdlib_wav(3, 1, ints)
        rate, theirs = wavfile.read(io.BytesIO(data))
        # SciPy keeps 24-bit samples in the top three bytes of an int32.
        np.testing.assert_array_equal(wav.parse(data).mono(), theirs / float(1 << 31))
        self.assertEqual(rate, 8000)

    def test_stereo_becomes_the_mean_of_its_channels(self) -> None:
        ints = np.array([[1000, -1000], [2000, 0], [-4000, -2000]])
        read = wav.parse(stdlib_wav(2, 2, ints))
        self.assertEqual((read.channels, read.frames), (2, 3))
        np.testing.assert_array_equal(read.mono(), ints.mean(axis=1) / 32768)

    def test_chunks_before_fmt_and_odd_sizes_are_skipped(self) -> None:
        """A LIST chunk of odd size comes first; the pad byte after it must be skipped too."""
        plain = wav.encode(8000, np.array([0.25, -0.5]))
        extra = b"LIST" + struct.pack("<I", 3) + b"abc" + b"\0"
        body = plain[12:]
        data = (
            b"RIFF"
            + struct.pack("<I", 4 + len(extra) + len(body))
            + b"WAVE"
            + extra
            + body
        )
        np.testing.assert_array_equal(wav.parse(data).mono(), [0.25, -0.5])

    def test_extensible_format_uses_its_sub_format(self) -> None:
        ints = np.array([100, -200, 300], dtype="<i2")
        fmt = struct.pack("<HHIIHH", wav.EXTENSIBLE, 1, 8000, 16000, 2, 16)
        fmt += struct.pack("<HHI", 22, 16, 4) + struct.pack("<H", wav.PCM) + bytes(14)
        chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt
        chunks += b"data" + struct.pack("<I", 6) + ints.tobytes()
        data = b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks
        np.testing.assert_array_equal(wav.parse(data).mono(), ints / 32768)

    def test_files_that_are_not_wav_are_refused_with_what_was_found(self) -> None:
        for data, message in (
            (b"OggS" + bytes(20), "not RIFF...WAVE"),
            (b"RIFF" + struct.pack("<I", 4) + b"WAVE", "no fmt chunk"),
            (wav.encode(8000, np.zeros(4))[:36], "no data chunk"),
        ):
            with (
                self.subTest(message=message),
                self.assertRaisesRegex(wav.WavError, message),
            ):
                wav.parse(data)
        alaw = bytearray(wav.encode(8000, np.zeros(4)))
        alaw[20:22] = struct.pack("<H", 6)
        with self.assertRaisesRegex(wav.WavError, "format tag 6"):
            wav.parse(bytes(alaw))


class Writing(unittest.TestCase):
    def test_written_files_open_in_the_wave_module_and_in_scipy(self) -> None:
        signal = np.array([0.0, 0.5, -0.5, 0.999, -1.0, 0.25, 0.1])
        data = wav.encode(16000, signal)
        with wave.open(io.BytesIO(data)) as theirs:
            self.assertEqual(
                (
                    theirs.getnchannels(),
                    theirs.getsampwidth(),
                    theirs.getframerate(),
                    theirs.getnframes(),
                ),
                (1, 2, 16000, 7),
            )
        rate, ints = wavfile.read(io.BytesIO(data))
        self.assertEqual(rate, 16000)
        np.testing.assert_array_equal(
            ints, np.round(signal * 32768).clip(-32768, 32767)
        )

    def test_round_trip_is_exact_to_half_a_step_and_clips_outside_the_range(
        self,
    ) -> None:
        signal = RNG.uniform(-1, 1, 1001)
        back = wav.parse(wav.encode(8000, signal)).mono()
        self.assertLessEqual(np.max(np.abs(back - signal)), 0.5 / 32768 + 1e-15)
        clipped = wav.parse(wav.encode(8000, np.array([1.5, -3.0]))).mono()
        np.testing.assert_array_equal(clipped, [32767 / 32768, -1.0])
        self.assertEqual(len(wav.encode(8000, np.zeros(3))) % 2, 0)


if __name__ == "__main__":
    unittest.main()
