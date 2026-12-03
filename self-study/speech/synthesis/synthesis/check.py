"""Whether a file holds speech at all: its format, its length for the text, and its energy above silence."""

from dataclasses import dataclass

import numpy as np

from synthesis.engines import Speech

FRAME = 0.02  # seconds
QUIET = -45.0  # dB below full scale: a frame under it is silence
LEAST_SPEECH = 0.4  # the share of the frames that must be above it
CLIPPED = 0.005  # the share of samples at full scale that is too much
PER_LETTER = (0.03, 0.25)  # seconds; people take about 0.07


@dataclass(frozen=True)
class Check:
    seconds: float
    peak: float
    level: float  # dB relative to full scale, of the frames that are not silence
    speech: float  # the share of frames that are not silence
    problems: tuple[str, ...]

    @property
    def ok(self) -> bool:
        return not self.problems


def inspect(speech: Speech, text: str) -> Check:
    samples = np.asarray(speech.samples, dtype=np.float64)
    letters = sum(c.isalnum() for c in text)
    size = max(round(FRAME * speech.rate), 1)
    frames = samples[: samples.size // size * size].reshape(-1, size)
    if not frames.size or not np.all(np.isfinite(samples)):
        return Check(speech.seconds, 0.0, -np.inf, 0.0, ("no samples to look at",))
    powers = np.mean(frames * frames, axis=1)
    loud = powers > 10 ** (QUIET / 10)
    share = float(np.mean(loud))
    peak = float(np.max(np.abs(samples)))
    level = float(10 * np.log10(np.mean(powers[loud]))) if share else -np.inf
    problems = []
    if share < LEAST_SPEECH:
        problems.append(f"only {share:.0%} of it is above {QUIET:g} dB")
    clipped = float(np.mean(np.abs(samples) > 0.999))
    if clipped > CLIPPED:
        problems.append(f"{clipped:.1%} of the samples are at full scale")
    low, high = (letters * bound for bound in PER_LETTER)
    if not low <= speech.seconds <= high:
        problems.append(f"{speech.seconds:.2f} s for {letters} letters")
    return Check(speech.seconds, peak, level, share, tuple(problems))
