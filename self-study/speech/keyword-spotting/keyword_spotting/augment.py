"""Changed copies of clips: moved in time, and mixed with noise at a chosen signal-to-noise ratio."""

from collections.abc import Iterator, Sequence
from dataclasses import replace

import numpy as np

from keyword_spotting.clips import LENGTH, RATE, SILENCE, Clip


def shift(samples: np.ndarray, by: int) -> np.ndarray:
    """The sound `by` samples later (or earlier, when negative), with zeros where there is nothing."""
    moved = np.zeros_like(samples)
    if by >= 0:
        moved[by:] = samples[: samples.shape[0] - by]
    else:
        moved[:by] = samples[-by:]
    return moved


def mix(samples: np.ndarray, noise: np.ndarray, snr_db: float) -> np.ndarray:
    """samples + g noise, with the gain g that makes 10 log10(P_samples / P_(g noise)) equal to snr_db.

    P is the mean of the squares. A clip or a noise with no energy is returned as it was.
    """
    power, other = (float(np.mean(np.square(x, dtype="f8"))) for x in (samples, noise))
    if power == 0.0 or other == 0.0:
        return samples
    gain = np.sqrt(power / (other * 10 ** (snr_db / 10)))
    return (samples + gain * noise).astype(np.float32)


def coloured(seconds: float, slope: float, rng: np.random.Generator) -> np.ndarray:
    """Noise whose power falls as 1 / f^slope, with a volume that wanders, scaled to a mean square of 1.

    A slope of 0 is white noise, a hiss; 1 is pink, as rain; 2 is brown, as a distant engine. The volume is the
    exponential of a random line with two points per second, and nothing is below 20 Hz.
    """
    count = round(seconds * RATE)
    spectrum = np.fft.rfft(rng.standard_normal(count))
    frequency = np.fft.rfftfreq(count, 1 / RATE)
    audible = frequency >= 20
    spectrum[audible] *= frequency[audible] ** (-slope / 2)
    spectrum[~audible] = 0
    points = rng.normal(0, 0.5, max(2, round(2 * seconds) + 1))
    volume = np.interp(
        np.linspace(0, len(points) - 1, count), range(len(points)), points
    )
    noise = np.fft.irfft(spectrum, count) * np.exp(volume)
    return (noise / np.sqrt(np.mean(noise**2))).astype(np.float32)


def slice_of(noise: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """A random second of a longer noise."""
    start = int(rng.integers(0, noise.shape[0] - LENGTH + 1))
    return noise[start : start + LENGTH]


def moved(clips: Sequence[Clip], seconds: float, seed: int) -> list[Clip]:
    """Each clip moved by a random time of up to `seconds`, earlier or later."""
    rng = np.random.default_rng(seed)
    limit = round(seconds * RATE)
    return [
        replace(c, samples=shift(c.samples, int(rng.integers(-limit, limit + 1))))
        for c in clips
    ]


def noisy(
    clips: Sequence[Clip],
    noises: Sequence[np.ndarray],
    snr_db: tuple[float, float],
    seed: int,
) -> list[Clip]:
    """Each clip with a random second of one of the noises, at a random ratio between the two of snr_db.

    The clips of silence stay as they are: their own noise is all they have.
    """
    rng = np.random.default_rng(seed)
    out = []
    for clip in clips:
        noise = slice_of(noises[int(rng.integers(len(noises)))], rng)
        ratio = float(rng.uniform(*snr_db))
        if clip.word != SILENCE:
            clip = replace(clip, samples=mix(clip.samples, noise, ratio))
        out.append(clip)
    return out


def copies(
    clips: Sequence[Clip], noises: Sequence[np.ndarray], count: int, seed: int
) -> Iterator[list[Clip]]:
    """`count` copies of the set, one at a time, each moved by up to 0.1 s and with noise 0 to 20 dB below the word."""
    for k in range(count):
        changed = moved(clips, 0.1, seed + 2 * k)
        yield noisy(changed, noises, (0.0, 20.0), seed + 2 * k + 1)
