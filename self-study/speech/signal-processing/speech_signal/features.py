"""From a signal to MFCCs: power spectrogram, mel energies, their logarithm and the DCT; and the deltas.

    x --> STFT --> |X|^2 --> mel filter bank --> 10 log10 --> DCT-II --> c[0 .. n_mfcc - 1]

The functions here are the ones other works of the speech track import: `mfcc` for the coefficients and
`extract` for every intermediate stage.
"""

from dataclasses import dataclass

import numpy as np

from speech_signal.filters import pre_emphasis
from speech_signal.mel import mel_filter_bank
from speech_signal.spectral import power, power_to_db, stft


def dct_matrix(size: int) -> np.ndarray:
    """The orthonormal DCT-II, C[k, m] = s_k cos(pi k (2m + 1) / (2 size)), s_0 = sqrt(1/size), s_k = sqrt(2/size).

    Its rows are orthonormal, so its transpose is its inverse (the DCT-III).
    """
    if size < 1:
        raise ValueError(f"a DCT of size {size}")
    k = np.arange(size)[:, None]
    m = np.arange(size)[None, :]
    matrix = np.sqrt(2.0 / size) * np.cos(np.pi * k * (2 * m + 1) / (2 * size))
    matrix[0] /= np.sqrt(2.0)
    return matrix


def dct(values: np.ndarray, count: int | None = None) -> np.ndarray:
    """The orthonormal DCT-II along the first axis (the mel bands), keeping the first count coefficients."""
    values = np.asarray(values, dtype=np.float64)
    matrix = dct_matrix(values.shape[0])
    return matrix[:count] @ values


@dataclass(frozen=True)
class Features:
    """Each stage of the extraction, all with one column per frame."""

    rate: int
    hop: int
    spectrum: np.ndarray  # complex STFT, n_fft / 2 + 1 rows
    power: np.ndarray  # |X|^2
    mel: np.ndarray  # mel energies, n_mels rows
    log_mel: np.ndarray  # 10 log10 of the mel energies, in dB
    mfcc: np.ndarray  # n_mfcc rows

    @property
    def frames(self) -> int:
        return self.mfcc.shape[1]


def extract(
    signal: np.ndarray,
    rate: int,
    n_mfcc: int = 13,
    n_fft: int = 512,
    hop: int | None = None,
    win_length: int | None = None,
    window_name: str = "hann",
    n_mels: int = 40,
    fmin: float = 0.0,
    fmax: float | None = None,
    htk: bool = False,
    norm: str | None = "slaney",
    top_db: float | None = 80.0,
    emphasis: float | None = None,
    center: bool = True,
) -> Features:
    """Every stage from the signal to the MFCCs, with the parameters of each stage.

    emphasis, when given, applies pre-emphasis with that coefficient first; top_db limits the range of the
    log mel energies, as power_to_db does.
    """
    if not 1 <= n_mfcc <= n_mels:
        raise ValueError(f"{n_mfcc} coefficients from {n_mels} mel bands")
    hop = n_fft // 4 if hop is None else hop
    signal = np.asarray(signal, dtype=np.float64)
    if emphasis is not None:
        signal = pre_emphasis(signal, emphasis)
    spectrum = stft(signal, n_fft, hop, win_length, window_name, center)
    energies = power(spectrum)
    bank = mel_filter_bank(rate, n_fft, n_mels, fmin, fmax, htk, norm)
    mel = bank @ energies
    log_mel = power_to_db(mel, top_db=top_db)
    return Features(rate, hop, spectrum, energies, mel, log_mel, dct(log_mel, n_mfcc))


def mfcc(signal: np.ndarray, rate: int, **options) -> np.ndarray:
    """The MFCCs of the signal, n_mfcc rows by one column per frame; the options are those of extract."""
    return extract(signal, rate, **options).mfcc


def delta(values: np.ndarray, width: int = 2) -> np.ndarray:
    """The slope of each row over time, by least squares on 2 * width + 1 frames:

        d_t = sum_{n=1}^{N} n (c_{t+n} - c_{t-n}) / (2 sum_{n=1}^{N} n^2),

    with the first and the last frames repeated beyond the ends. Applied twice it gives the delta-deltas.
    """
    if width < 1:
        raise ValueError(f"a delta width of {width}")
    values = np.asarray(values, dtype=np.float64)
    frames = values.shape[-1]
    padded = np.pad(
        values, [(0, 0)] * (values.ndim - 1) + [(width, width)], mode="edge"
    )
    total = np.zeros_like(values)
    for n in range(1, width + 1):
        total += n * (
            padded[..., width + n : width + n + frames]
            - padded[..., width - n : width - n + frames]
        )
    return total / (2 * sum(n * n for n in range(1, width + 1)))
