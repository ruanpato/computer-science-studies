"""Pitch estimation by autocorrelation, frame by frame.

A voiced sound repeats every T0 = 1 / f0 seconds, so its autocorrelation
    r[tau] = sum_n x[n] x[n + tau]
has a peak at the lag tau = T0 * rate. The estimator looks for the highest peak between the lags of the
highest and the lowest pitch allowed, refines it with a parabola through the three samples around it, and
calls the frame unvoiced when the peak is lower than a fraction of r[0], the energy of the frame.
"""

from dataclasses import dataclass

import numpy as np

from speech_signal.fourier import irfft, rfft
from speech_signal.spectral import frame


def autocorrelation(x: np.ndarray) -> np.ndarray:
    """r[tau] for tau = 0 .. N - 1 along the last axis, as the inverse DFT of |X|^2.

    The signal is padded to at least 2N samples first, so that the circular correlation of the DFT equals
    the linear one.
    """
    x = np.asarray(x, dtype=np.float64)
    n = x.shape[-1]
    size = 1
    while size < 2 * n:
        size *= 2
    spectrum = rfft(x, size)
    return irfft(np.abs(spectrum) ** 2, size)[..., :n]


def _first_peak(r: np.ndarray, shortest: int, longest: int) -> int:
    """The shortest lag whose local maximum reaches 90% of the highest one in [shortest, longest].

    A periodic signal also repeats at 2 T0, 3 T0, ..., with peaks almost as high as the one at T0; taking the
    first high peak instead of the highest avoids reporting half the pitch.
    """
    span = r[shortest : longest + 1]
    best = span.max()
    if best <= 0:
        return shortest + int(np.argmax(span))
    inner = np.arange(max(shortest, 1), min(longest, r.shape[0] - 2) + 1)
    peaks = inner[(r[inner] >= r[inner - 1]) & (r[inner] >= r[inner + 1])]
    high = peaks[r[peaks] >= 0.9 * best]
    return int(high[0]) if high.size else shortest + int(np.argmax(span))


@dataclass(frozen=True)
class PitchTrack:
    times: np.ndarray  # seconds, the centre of each frame
    f0: np.ndarray  # Hz, 0 where the frame is unvoiced
    strength: np.ndarray  # r[tau] / r[0] at the chosen lag

    @property
    def voiced(self) -> np.ndarray:
        return self.f0 > 0

    def median(self) -> float:
        """The median pitch of the voiced frames, or 0 when no frame is voiced."""
        return float(np.median(self.f0[self.voiced])) if self.voiced.any() else 0.0


def estimate(
    signal: np.ndarray,
    rate: int,
    fmin: float = 60.0,
    fmax: float = 400.0,
    frame_seconds: float = 0.04,
    hop_seconds: float = 0.01,
    threshold: float = 0.45,
) -> PitchTrack:
    """The pitch of each frame of the signal, between fmin and fmax Hz."""
    if not 0 < fmin < fmax < rate / 2:
        raise ValueError(f"fmin {fmin:g} and fmax {fmax:g} Hz at {rate} Hz")
    length = round(frame_seconds * rate)
    hop = max(1, round(hop_seconds * rate))
    shortest = max(1, int(np.floor(rate / fmax)))
    longest = int(np.ceil(rate / fmin))
    if longest + 2 > length:
        raise ValueError(
            f"frames of {frame_seconds * 1000:g} ms hold {length} samples; the lowest pitch, "
            f"{fmin:g} Hz, needs at least {longest + 2}"
        )
    frames = frame(signal, length, hop)
    frames = frames - frames.mean(axis=1, keepdims=True)
    r = autocorrelation(frames)
    energy = r[:, 0]
    # Divide r[tau] by the overlap N - tau, so that long lags are not penalised for summing fewer terms.
    normalised = r * length / (length - np.arange(length))
    lags = np.array([_first_peak(row, shortest, longest) for row in normalised])
    rows = np.arange(frames.shape[0])
    peak = normalised[rows, lags]
    left = normalised[rows, lags - 1]
    right = normalised[rows, np.minimum(lags + 1, length - 1)]
    curvature = left - 2 * peak + right
    with np.errstate(divide="ignore", invalid="ignore"):
        offset = np.where(curvature < 0, 0.5 * (left - right) / curvature, 0.0)
        strength = np.where(energy > 0, peak / energy, 0.0)
    f0 = rate / (lags + np.clip(offset, -0.5, 0.5))
    silent = energy <= 1e-8 * length
    voiced = (strength >= threshold) & ~silent
    times = (np.arange(frames.shape[0]) * hop + length / 2) / rate
    return PitchTrack(times, np.where(voiced, f0, 0.0), strength)
