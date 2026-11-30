"""Windows, framing, the short-time Fourier transform, its inverse and the spectrogram.

The layout follows the usual one in speech libraries: a spectrogram has one row per frequency bin and one
column per frame, and with center=True frame t is centred on sample t * hop of the signal, which is padded
with n_fft / 2 zeros at each end.
"""

import numpy as np

from speech_signal.fourier import irfft, rfft

WINDOWS = ("hann", "hamming", "rectangular")


def window(name: str, length: int, periodic: bool = True) -> np.ndarray:
    """A window of the given length; periodic divides by length, symmetric by length - 1.

    hann:    w[n] = 0.5 - 0.5 cos(2 pi n / D)
    hamming: w[n] = 0.54 - 0.46 cos(2 pi n / D)
    The periodic form is the one for spectral analysis: its copies, shifted by a quarter of their length,
    add up to a constant. The symmetric form is the one for filter design.
    """
    if length < 1:
        raise ValueError(f"a window of {length} samples")
    if name == "rectangular":
        return np.ones(length)
    if length == 1:
        return np.ones(1)
    denominator = length if periodic else length - 1
    phase = 2 * np.pi * np.arange(length) / denominator
    if name == "hann":
        return 0.5 - 0.5 * np.cos(phase)
    if name == "hamming":
        return 0.54 - 0.46 * np.cos(phase)
    raise ValueError(f"unknown window {name!r}; the windows are {', '.join(WINDOWS)}")


def frame(signal: np.ndarray, length: int, hop: int) -> np.ndarray:
    """The frames of the signal, one per row: rows t hold signal[t * hop : t * hop + length].

    The rows are views into the signal, not copies; there are 1 + (N - length) // hop of them.
    """
    signal = np.asarray(signal, dtype=np.float64)
    if hop < 1:
        raise ValueError(f"a hop of {hop} samples")
    if signal.shape[-1] < length:
        raise ValueError(
            f"a signal of {signal.shape[-1]} samples is shorter than one frame of {length}"
        )
    return np.lib.stride_tricks.sliding_window_view(signal, length)[::hop]


def _analysis_window(name: str, n_fft: int, win_length: int | None) -> np.ndarray:
    win_length = n_fft if win_length is None else win_length
    if not 1 <= win_length <= n_fft:
        raise ValueError(f"a window of {win_length} samples in frames of {n_fft}")
    short = window(name, win_length)
    left = (n_fft - win_length) // 2
    return np.pad(short, (left, n_fft - win_length - left))


def stft(
    signal: np.ndarray,
    n_fft: int = 512,
    hop: int | None = None,
    win_length: int | None = None,
    window_name: str = "hann",
    center: bool = True,
) -> np.ndarray:
    """The STFT, X[k, t] = sum_n w[n] x[t * hop + n] e^{-2 pi i k n / n_fft}, with k = 0 .. n_fft / 2.

    hop is n_fft / 4 by default. A window shorter than n_fft is centred in the frame and padded with zeros.
    """
    hop = n_fft // 4 if hop is None else hop
    signal = np.asarray(signal, dtype=np.float64)
    if center:
        signal = np.pad(signal, n_fft // 2)
    frames = frame(signal, n_fft, hop) * _analysis_window(
        window_name, n_fft, win_length
    )
    return rfft(frames).T


def istft(
    spectrogram: np.ndarray,
    hop: int | None = None,
    win_length: int | None = None,
    window_name: str = "hann",
    center: bool = True,
    length: int | None = None,
) -> np.ndarray:
    """The signal back from its STFT, by weighted overlap-add.

    Each frame is transformed back, multiplied by the window again and added at its place; the sum is
    divided by the sum of the squared windows, y[n] = sum_t w[n - tH] x_t[n - tH] / sum_t w^2[n - tH].
    This is the least-squares estimate of Griffin and Lim, exact when the STFT was not changed.
    """
    spectrogram = np.asarray(spectrogram)
    n_fft = 2 * (spectrogram.shape[0] - 1)
    hop = n_fft // 4 if hop is None else hop
    w = _analysis_window(window_name, n_fft, win_length)
    frames = irfft(spectrogram.T, n_fft) * w
    count = frames.shape[0]
    total = n_fft + hop * (count - 1)
    signal = np.zeros(total)
    weight = np.zeros(total)
    for t in range(count):
        signal[t * hop : t * hop + n_fft] += frames[t]
        weight[t * hop : t * hop + n_fft] += w * w
    covered = weight > 1e-10
    signal[covered] /= weight[covered]
    if center:
        signal = signal[n_fft // 2 :]
        signal = signal[: total - n_fft] if length is None else signal
    return signal if length is None else _fit(signal, length)


def _fit(signal: np.ndarray, length: int) -> np.ndarray:
    if signal.shape[0] >= length:
        return signal[:length]
    return np.pad(signal, (0, length - signal.shape[0]))


def power(spectrogram: np.ndarray) -> np.ndarray:
    """|X[k, t]|^2, the energy of each bin in each frame."""
    return np.abs(spectrogram) ** 2


def power_spectrogram(signal: np.ndarray, **options) -> np.ndarray:
    return power(stft(signal, **options))


def power_to_db(
    values: np.ndarray,
    ref: float = 1.0,
    amin: float = 1e-10,
    top_db: float | None = 80.0,
) -> np.ndarray:
    """10 log10(max(amin, S) / ref), with the values more than top_db below the largest raised to it."""
    values = np.asarray(values, dtype=np.float64)
    db = 10.0 * np.log10(np.maximum(amin, values)) - 10.0 * np.log10(max(amin, ref))
    if top_db is not None:
        if top_db < 0:
            raise ValueError(f"top_db of {top_db}; it must be 0 or more")
        db = np.maximum(db, db.max() - top_db)
    return db


def frame_times(frames: int, hop: int, rate: float) -> np.ndarray:
    """The time in seconds of the centre of each frame, for a centred STFT."""
    return np.arange(frames) * hop / rate
