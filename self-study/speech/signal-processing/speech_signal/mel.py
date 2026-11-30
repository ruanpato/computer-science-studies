"""The mel scale and the mel filter bank.

Two mel scales are in use. The HTK one is m = 2595 log10(1 + f / 700). The Slaney one, from the Auditory
Toolbox and the default of librosa, is linear below 1 kHz, m = 3 f / 200, and logarithmic above it,
m = 15 + 27 ln(f / 1000) / ln(6.4); both give about 1000 HTK mels or 15 Slaney mels at 1 kHz.
"""

import numpy as np

from speech_signal.fourier import frequencies

SLANEY_STEP_HZ = 200.0 / 3.0
SLANEY_BREAK_HZ = 1000.0
SLANEY_BREAK_MEL = SLANEY_BREAK_HZ / SLANEY_STEP_HZ  # 15
SLANEY_LOG_STEP = np.log(6.4) / 27.0


def hz_to_mel(hz: np.ndarray | float, htk: bool = False) -> np.ndarray:
    hz = np.asarray(hz, dtype=np.float64)
    if htk:
        return 2595.0 * np.log10(1.0 + hz / 700.0)
    linear = hz / SLANEY_STEP_HZ
    above = hz >= SLANEY_BREAK_HZ
    logarithmic = (
        SLANEY_BREAK_MEL
        + np.log(np.maximum(hz, SLANEY_BREAK_HZ) / SLANEY_BREAK_HZ) / SLANEY_LOG_STEP
    )
    return np.where(above, logarithmic, linear)


def mel_to_hz(mel: np.ndarray | float, htk: bool = False) -> np.ndarray:
    mel = np.asarray(mel, dtype=np.float64)
    if htk:
        return 700.0 * (10.0 ** (mel / 2595.0) - 1.0)
    linear = mel * SLANEY_STEP_HZ
    above = mel >= SLANEY_BREAK_MEL
    logarithmic = SLANEY_BREAK_HZ * np.exp(
        SLANEY_LOG_STEP * (np.maximum(mel, SLANEY_BREAK_MEL) - SLANEY_BREAK_MEL)
    )
    return np.where(above, logarithmic, linear)


def mel_frequencies(
    count: int, fmin: float, fmax: float, htk: bool = False
) -> np.ndarray:
    """count frequencies in Hz, evenly spaced on the mel scale from fmin to fmax."""
    return mel_to_hz(
        np.linspace(hz_to_mel(fmin, htk), hz_to_mel(fmax, htk), count), htk
    )


def mel_filter_bank(
    rate: float,
    n_fft: int,
    n_mels: int = 40,
    fmin: float = 0.0,
    fmax: float | None = None,
    htk: bool = False,
    norm: str | None = "slaney",
) -> np.ndarray:
    """The weights of n_mels triangular filters on the n_fft / 2 + 1 bins of a spectrum, one row per filter.

    The n_mels + 2 edges f_0 < f_1 < ... are evenly spaced in mels. Filter m rises from 0 at f_{m-1} to 1 at
    f_m and falls back to 0 at f_{m+1}:
        H_m(f) = max(0, min((f - f_{m-1}) / (f_m - f_{m-1}), (f_{m+1} - f) / (f_{m+1} - f_m))).
    With norm="slaney" each triangle is divided by half its base, 2 / (f_{m+1} - f_{m-1}), so that every
    filter has the same area and a wide filter at high frequencies does not collect more energy.
    """
    fmax = rate / 2.0 if fmax is None else fmax
    if not 0 <= fmin < fmax <= rate / 2.0:
        raise ValueError(
            f"fmin {fmin:g} Hz and fmax {fmax:g} Hz; they need 0 <= fmin < fmax <= {rate / 2:g} Hz"
        )
    if n_mels < 1:
        raise ValueError(f"{n_mels} mel filters")
    if norm not in (None, "slaney"):
        raise ValueError(f"norm {norm!r}; it is 'slaney' or None")
    bins = frequencies(rate, n_fft)
    edges = mel_frequencies(n_mels + 2, fmin, fmax, htk)
    widths = np.diff(edges)
    distance = edges[:, None] - bins[None, :]  # f_j - f for each edge j and bin
    rising = -distance[:-2] / widths[:-1, None]
    falling = distance[2:] / widths[1:, None]
    weights = np.maximum(0.0, np.minimum(rising, falling))
    if norm == "slaney":
        weights *= (2.0 / (edges[2:] - edges[:-2]))[:, None]
    return weights
