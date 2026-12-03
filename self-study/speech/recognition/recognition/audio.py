"""Audio conversion: any WAV file becomes the one format that both recognisers receive.

That format is mono, 16000 samples per second and 16-bit integers. The channels are averaged and another
rate is changed by a polyphase filter. Whisper wants floats, so it receives the same integers divided by
32768: both recognisers hear exactly the same samples.
"""

from dataclasses import dataclass
from math import gcd
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

from recognition.siblings import wav

RATE = 16_000


class AudioError(ValueError):
    """A file that cannot be converted; the message says what was found."""


@dataclass(frozen=True)
class Audio:
    samples: np.ndarray  # int16, mono, RATE samples per second

    @property
    def seconds(self) -> float:
        return self.samples.shape[0] / RATE

    @property
    def floats(self) -> np.ndarray:
        return self.samples.astype(np.float32) / 32768.0


def convert(samples: np.ndarray, rate: int) -> Audio:
    """Samples in [-1, 1) at any rate, mono or with one column per channel."""
    samples = np.asarray(samples, dtype=np.float64)
    if samples.ndim == 2:
        samples = samples.mean(axis=1)
    if samples.size == 0:
        raise AudioError("the file has no samples")
    if not np.all(np.isfinite(samples)):
        raise AudioError("the file has samples that are not numbers")
    if rate != RATE:
        divisor = gcd(rate, RATE)
        samples = resample_poly(samples, RATE // divisor, rate // divisor)
    scaled = np.clip(np.round(samples * 32768.0), -32768, 32767)
    return Audio(scaled.astype(np.int16))


def parse(data: bytes) -> Audio:
    """The bytes of a WAV file, converted."""
    try:
        found = wav.parse(data)
    except wav.WavError as error:
        raise AudioError(str(error)) from error
    return convert(found.samples, found.rate)


def read(path: str | Path) -> Audio:
    return parse(Path(path).read_bytes())
