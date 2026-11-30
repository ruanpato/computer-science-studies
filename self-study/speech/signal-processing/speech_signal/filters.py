"""Linear filters: the difference equation, pre-emphasis, first-order low-pass and high-pass filters,
windowed-sinc FIR filters, and the frequency response of any of them.

A filter with coefficients b and a computes
    a[0] y[n] = sum_k b[k] x[n - k] - sum_{k >= 1} a[k] y[n - k],
starting from rest (x and y are 0 before the first sample). Its frequency response is
    H(e^{i w}) = B(e^{i w}) / A(e^{i w}) = sum_k b[k] e^{-i w k} / sum_k a[k] e^{-i w k}.
"""

import numpy as np

from speech_signal.fourier import fft
from speech_signal.spectral import window


def lfilter(b: np.ndarray, a: np.ndarray, x: np.ndarray) -> np.ndarray:
    """The output of the difference equation, starting from rest.

    The feed-forward part is a convolution; the feedback part runs sample by sample, since each output
    depends on the ones before it.
    """
    b = np.atleast_1d(np.asarray(b, dtype=np.float64))
    a = np.atleast_1d(np.asarray(a, dtype=np.float64))
    x = np.asarray(x, dtype=np.float64)
    if a[0] == 0:
        raise ValueError("a[0] must not be 0")
    b, a = b / a[0], a / a[0]
    forward = np.convolve(x, b)[: x.shape[0]]
    if a.shape[0] == 1:
        return forward
    # y keeps `order` zeros in front, so y[n : n + order] reversed holds y[n - 1], ..., y[n - order].
    feedback = a[1:][::-1]
    order = feedback.shape[0]
    y = np.zeros(x.shape[0] + order)
    for n in range(x.shape[0]):
        y[n + order] = forward[n] - feedback @ y[n : n + order]
    return y[order:]


def pre_emphasis(x: np.ndarray, coefficient: float = 0.97) -> np.ndarray:
    """y[n] = x[n] - a x[n - 1], with y[0] = x[0]: a first-order high-pass that lifts the high bands.

    Voiced speech loses about 6 dB per octave above its pitch; pre-emphasis gives most of it back.
    """
    x = np.asarray(x, dtype=np.float64)
    y = x.copy()
    y[1:] -= coefficient * x[:-1]
    return y


def de_emphasis(y: np.ndarray, coefficient: float = 0.97) -> np.ndarray:
    """The inverse of pre_emphasis: x[n] = y[n] + a x[n - 1]."""
    return lfilter([1.0], [1.0, -coefficient], y)


def one_pole_low_pass(cutoff: float, rate: float) -> tuple[np.ndarray, np.ndarray]:
    """The RC low-pass filter in discrete time: y[n] = y[n - 1] + alpha (x[n] - y[n - 1]).

    With RC = 1 / (2 pi f_c) and dt = 1 / rate, alpha = dt / (RC + dt).
    """
    _check_cutoff(cutoff, rate)
    rc = 1.0 / (2 * np.pi * cutoff)
    dt = 1.0 / rate
    alpha = dt / (rc + dt)
    return np.array([alpha]), np.array([1.0, alpha - 1.0])


def one_pole_high_pass(cutoff: float, rate: float) -> tuple[np.ndarray, np.ndarray]:
    """The RC high-pass filter in discrete time: y[n] = beta (y[n - 1] + x[n] - x[n - 1]).

    With RC = 1 / (2 pi f_c) and dt = 1 / rate, beta = RC / (RC + dt).
    """
    _check_cutoff(cutoff, rate)
    rc = 1.0 / (2 * np.pi * cutoff)
    dt = 1.0 / rate
    beta = rc / (rc + dt)
    return np.array([beta, -beta]), np.array([1.0, -beta])


def fir(
    taps: int,
    cutoff: float,
    rate: float,
    kind: str = "low",
    window_name: str = "hamming",
) -> np.ndarray:
    """A linear-phase FIR filter by the window method.

    The ideal low-pass filter with cutoff f_c has the impulse response h[m] = 2 f sinc(2 f m), with
    f = f_c / rate and sinc(u) = sin(pi u) / (pi u). It is infinite, so it is cut to `taps` samples around
    m = 0 and multiplied by a symmetric window. The ideal high-pass is the all-pass minus the low-pass,
    h[m] = sinc(m) - 2 f sinc(2 f m), and needs an odd number of taps (a zero at the Nyquist frequency
    otherwise). The result is scaled to a gain of exactly 1 at 0 Hz (low) or at the Nyquist frequency (high).
    """
    _check_cutoff(cutoff, rate)
    if taps < 1:
        raise ValueError(f"{taps} taps")
    if kind not in ("low", "high"):
        raise ValueError(f"kind {kind!r}; it is 'low' or 'high'")
    if kind == "high" and taps % 2 == 0:
        raise ValueError(
            f"a high-pass FIR filter needs an odd number of taps, not {taps}"
        )
    edge = 2.0 * cutoff / rate  # the cutoff as a fraction of the Nyquist frequency
    m = np.arange(taps) - (taps - 1) / 2.0
    h = edge * np.sinc(edge * m)
    if kind == "high":
        h = np.sinc(m) - h
    h = h * window(window_name, taps, periodic=False)
    at = 0.0 if kind == "low" else 1.0
    return h / np.sum(h * np.cos(np.pi * m * at))


def frequency_response(
    b: np.ndarray, a: np.ndarray = (1.0,), points: int = 512
) -> tuple[np.ndarray, np.ndarray]:
    """H at the angular frequencies w = pi k / points, k = 0 .. points - 1, from 0 up to the Nyquist one.

    B and A are evaluated as DFTs of the coefficients zero-padded to 2 * points samples, whose bin k lies at
    exactly 2 pi k / (2 points).
    """
    b = np.atleast_1d(np.asarray(b, dtype=np.float64))
    a = np.atleast_1d(np.asarray(a, dtype=np.float64))
    size = 2 * points
    while size < max(b.shape[0], a.shape[0]):
        size *= 2
    numerator = fft(np.pad(b, (0, size - b.shape[0])))
    denominator = fft(np.pad(a, (0, size - a.shape[0])))
    step = size // (2 * points)
    w = np.pi * np.arange(points) / points
    return w, (numerator / denominator)[: points * step : step]


def gain_db(b: np.ndarray, a: np.ndarray, frequency: float, rate: float) -> float:
    """The gain of the filter at one frequency, in decibels: 20 log10 |H(e^{i 2 pi f / rate})|."""
    w = 2 * np.pi * frequency / rate
    k = np.arange(max(len(np.atleast_1d(b)), len(np.atleast_1d(a))))
    b = np.pad(np.atleast_1d(b), (0, k.shape[0] - len(np.atleast_1d(b))))
    a = np.pad(np.atleast_1d(a), (0, k.shape[0] - len(np.atleast_1d(a))))
    z = np.exp(-1j * w * k)
    return float(20 * np.log10(abs((b @ z) / (a @ z))))


def _check_cutoff(cutoff: float, rate: float) -> None:
    if not 0 < cutoff < rate / 2:
        raise ValueError(
            f"a cutoff of {cutoff:g} Hz at {rate:g} Hz; it must lie between 0 and {rate / 2:g} Hz"
        )
