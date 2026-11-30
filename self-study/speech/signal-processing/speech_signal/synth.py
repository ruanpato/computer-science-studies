"""Synthetic signals with known answers: sines, chirps, seeded noise and a vowel from a source and filters.

Each named signal belongs to an invented household, so that the demo and the examples can talk about it:
Dona Zuleica's kettle, Uncle Juca's slide whistle, Geladão the old fridge and Bip-Bop the kitchen robot.
"""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from speech_signal.filters import lfilter

RATE = 16000


def times(seconds: float, rate: int = RATE) -> np.ndarray:
    return np.arange(round(seconds * rate)) / rate


def sine(
    frequency: float,
    seconds: float = 1.0,
    rate: int = RATE,
    amplitude: float = 0.5,
    phase: float = 0.0,
) -> np.ndarray:
    """x[n] = A sin(2 pi f n / rate + phase)."""
    return amplitude * np.sin(2 * np.pi * frequency * times(seconds, rate) + phase)


def chirp(
    start: float,
    end: float,
    seconds: float = 1.0,
    rate: int = RATE,
    amplitude: float = 0.5,
) -> np.ndarray:
    """A linear chirp, x(t) = A cos(2 pi (f0 t + (f1 - f0) t^2 / (2 T))): its frequency goes from f0 to f1."""
    t = times(seconds, rate)
    return amplitude * np.cos(
        2 * np.pi * (start * t + (end - start) * t * t / (2 * seconds))
    )


def noise(
    seconds: float = 1.0, rate: int = RATE, amplitude: float = 0.1, seed: int = 2026
) -> np.ndarray:
    """White Gaussian noise with standard deviation `amplitude`, the same for the same seed."""
    return amplitude * np.random.default_rng(seed).standard_normal(
        round(seconds * rate)
    )


def resonator(frequency: float, bandwidth: float, rate: int = RATE):
    """A two-pole resonator, y[n] = x[n] + 2 r cos(theta) y[n-1] - r^2 y[n-2], scaled to gain 1 at 0 Hz.

    The poles r e^{+-i theta}, with theta = 2 pi F / rate and r = e^{-pi B / rate}, give a peak at F Hz
    about B Hz wide: the model of one formant of the vocal tract.
    """
    theta = 2 * np.pi * frequency / rate
    r = np.exp(-np.pi * bandwidth / rate)
    a = np.array([1.0, -2 * r * np.cos(theta), r * r])
    return np.array([a.sum()]), a


def vowel(
    pitch: float = 120.0,
    formants: tuple[tuple[float, float], ...] = (
        (730.0, 90.0),
        (1090.0, 110.0),
        (2440.0, 170.0),
    ),
    seconds: float = 1.0,
    rate: int = RATE,
    pitch_end: float | None = None,
) -> np.ndarray:
    """An "aah" in the source-filter model: a train of pulses at the pitch through one resonator per formant.

    The pulses come once per period; with pitch_end the pitch glides linearly to it, as at the end of a
    question. The result is scaled to a peak of 0.5.
    """
    n = round(seconds * rate)
    pitch_end = pitch if pitch_end is None else pitch_end
    f0 = np.linspace(pitch, pitch_end, n)
    cycles = np.cumsum(f0) / rate
    source = np.zeros(n)
    source[np.flatnonzero(np.diff(np.floor(cycles), prepend=-1.0) > 0)] = 1.0
    signal = source - source.mean()
    for frequency, bandwidth in formants:
        b, a = resonator(frequency, bandwidth, rate)
        signal = lfilter(b, a, signal)
    return 0.5 * signal / np.max(np.abs(signal))


@dataclass(frozen=True)
class Synthetic:
    name: str
    description: str
    make: Callable[[], np.ndarray]
    rate: int = RATE


def _fridge() -> np.ndarray:
    hum = sum(
        amplitude * np.sin(2 * np.pi * frequency * times(1.0))
        for frequency, amplitude in ((60.0, 0.3), (120.0, 0.15), (180.0, 0.08))
    )
    return hum + sine(440.0, amplitude=0.1) + noise(amplitude=0.05)


SIGNALS = {
    signal.name: signal
    for signal in (
        Synthetic(
            "kettle",
            "Dona Zuleica's kettle whistles: a sine at 2000 Hz for 1 s",
            lambda: sine(2000.0),
        ),
        Synthetic(
            "slide-whistle",
            "Uncle Juca's slide whistle: a linear chirp from 300 to 3000 Hz in 1.5 s",
            lambda: chirp(300.0, 3000.0, 1.5),
        ),
        Synthetic(
            "fridge",
            "Geladão, the old fridge: a hum at 60 Hz and its harmonics, a radio at 440 Hz and hiss",
            _fridge,
        ),
        Synthetic(
            "robot",
            "Bip-Bop, the kitchen robot, says 'aah' at 120 Hz",
            lambda: vowel(120.0),
        ),
        Synthetic(
            "robot-question",
            "Bip-Bop asks 'aah?': the pitch rises from 110 to 180 Hz",
            lambda: vowel(110.0, pitch_end=180.0, seconds=1.2),
        ),
        Synthetic(
            "noise",
            "white noise from seed 2026, standard deviation 0.1",
            lambda: noise(),
        ),
    )
}
