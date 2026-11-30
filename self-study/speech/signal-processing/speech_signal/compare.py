"""Each stage of the package against a reference on the same data: SciPy and NumPy, closed forms, and
librosa when it is installed.

Each row gives the largest absolute difference between the two results, the largest absolute value of the
reference, and passes when the difference is at most tolerance * max(1, that value).
"""

import io
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from speech_signal import features, filters, fourier, mel, pitch, spectral, wav


@dataclass(frozen=True)
class Parameters:
    n_fft: int = 512
    hop: int = 128
    n_mels: int = 40
    n_mfcc: int = 13
    emphasis: float = 0.97


@dataclass(frozen=True)
class Row:
    stage: str
    reference: str
    difference: float
    scale: float
    tolerance: float

    @property
    def passed(self) -> bool:
        return bool(self.difference <= self.tolerance * max(1.0, self.scale))


def _row(stage: str, reference: str, ours, theirs, tolerance: float = 1e-10) -> Row:
    ours = np.asarray(ours)
    theirs = np.asarray(theirs)
    if ours.shape != theirs.shape:
        return Row(
            stage,
            f"{reference} (shapes {ours.shape} and {theirs.shape})",
            np.inf,
            0.0,
            tolerance,
        )
    difference = float(np.max(np.abs(ours - theirs))) if ours.size else 0.0
    scale = float(np.max(np.abs(theirs))) if theirs.size else 0.0
    return Row(stage, reference, difference, scale, tolerance)


def against_scipy(
    signal: np.ndarray, rate: int, p: Parameters = Parameters()
) -> list[Row]:
    """Every stage checked with SciPy, NumPy or a closed form."""
    from scipy import fft as scipy_fft
    from scipy import signal as scipy_signal
    from scipy.io import wavfile

    rows = []
    encoded = wav.encode(rate, signal)
    reference_rate, ints = wavfile.read(io.BytesIO(encoded))
    ours = wav.parse(encoded)
    rows.append(
        _row(
            "WAV, 16-bit PCM",
            "scipy.io.wavfile.read / 32768",
            ours.mono(),
            ints / 32768.0,
            0.0,
        )
    )
    rows.append(
        _row("sample rate", "scipy.io.wavfile.read", ours.rate, reference_rate, 0.0)
    )

    rows.append(
        _row(
            "Hann window, periodic",
            "scipy.signal.get_window(fftbins=True)",
            spectral.window("hann", p.n_fft),
            scipy_signal.get_window("hann", p.n_fft, fftbins=True),
            1e-15,
        )
    )
    rows.append(
        _row(
            "Hamming window, symmetric",
            "scipy.signal.get_window(fftbins=False)",
            spectral.window("hamming", 101, periodic=False),
            scipy_signal.get_window("hamming", 101, fftbins=False),
            1e-15,
        )
    )

    frames = spectral.frame(signal, p.n_fft, p.hop)
    rows.append(
        _row(
            "FFT of the frames, radix 2",
            "scipy.fft.rfft",
            fourier.rfft(frames),
            scipy_fft.rfft(frames),
            1e-12,
        )
    )
    odd = frames[:, : p.n_fft - 1]
    rows.append(
        _row(
            f"DFT of {odd.shape[1]} samples, Bluestein",
            "scipy.fft.rfft",
            fourier.rfft(odd),
            scipy_fft.rfft(odd),
            1e-11,
        )
    )

    ours_stft = spectral.stft(signal, p.n_fft, p.hop)
    shortfft = scipy_signal.ShortTimeFFT(
        spectral.window("hann", p.n_fft), p.hop, rate, mfft=p.n_fft, phase_shift=None
    )
    theirs_stft = shortfft.stft(signal, p0=0, p1=ours_stft.shape[1])
    rows.append(
        _row(
            "STFT, centred",
            "scipy.signal.ShortTimeFFT.stft",
            ours_stft,
            theirs_stft,
            1e-12,
        )
    )
    rows.append(
        _row(
            "inverse STFT",
            "the signal itself",
            spectral.istft(ours_stft, p.hop, length=signal.shape[0]),
            signal,
            1e-12,
        )
    )

    rows.append(
        _row(
            f"pre-emphasis, a = {p.emphasis}",
            "scipy.signal.lfilter([1, -a], [1])",
            filters.pre_emphasis(signal, p.emphasis),
            scipy_signal.lfilter([1.0, -p.emphasis], [1.0], signal),
            1e-12,
        )
    )
    cutoff = rate / 8
    for name, design in (
        ("low", filters.one_pole_low_pass),
        ("high", filters.one_pole_high_pass),
    ):
        b, a = design(cutoff, rate)
        rows.append(
            _row(
                f"one-pole {name}-pass at {cutoff:g} Hz",
                "scipy.signal.lfilter",
                filters.lfilter(b, a, signal),
                scipy_signal.lfilter(b, a, signal),
                1e-12,
            )
        )
        _w, response = filters.frequency_response(b, a, 512)
        _, theirs_response = scipy_signal.freqz(b, a, 512)
        rows.append(
            _row(
                f"response of the {name}-pass",
                "scipy.signal.freqz",
                response,
                theirs_response,
                1e-12,
            )
        )
    for kind, pass_zero in (("low", True), ("high", False)):
        rows.append(
            _row(
                f"FIR {kind}-pass, 101 taps, Hamming",
                "scipy.signal.firwin",
                filters.fir(101, cutoff, rate, kind),
                scipy_signal.firwin(101, cutoff, fs=rate, pass_zero=pass_zero),
                1e-14,
            )
        )

    extracted = features.extract(
        signal, rate, p.n_mfcc, p.n_fft, p.hop, n_mels=p.n_mels
    )
    rows.append(
        _row(
            "DCT-II, orthonormal",
            "scipy.fft.dct(norm='ortho')",
            extracted.mfcc,
            scipy_fft.dct(extracted.log_mel, type=2, norm="ortho", axis=0)[: p.n_mfcc],
            1e-12,
        )
    )
    rows.append(
        _row(
            "deltas, width 2",
            "scipy.signal.savgol_filter(5, 1, deriv=1)",
            features.delta(extracted.mfcc),
            scipy_signal.savgol_filter(
                extracted.mfcc, 5, 1, deriv=1, mode="nearest", axis=-1
            ),
            1e-12,
        )
    )
    piece = signal[:640]
    rows.append(
        _row(
            "autocorrelation",
            "scipy.signal.correlate(mode='full')",
            pitch.autocorrelation(piece),
            scipy_signal.correlate(piece, piece, mode="full")[piece.shape[0] - 1 :],
            1e-12,
        )
    )

    rows.append(
        _row(
            "Slaney mel scale",
            "closed form: 15 at 1 kHz, 42 at 6.4 kHz",
            mel.hz_to_mel([500.0, 1000.0, 6400.0]),
            [7.5, 15.0, 42.0],
            1e-14,
        )
    )
    rows.append(
        _row(
            "HTK mel scale",
            "closed form: 2595 log10 2 at 700 Hz",
            mel.hz_to_mel(700.0, htk=True),
            2595.0 * np.log10(2.0),
            1e-14,
        )
    )
    bank = mel.mel_filter_bank(rate, p.n_fft, p.n_mels, norm=None)
    edges = mel.mel_frequencies(p.n_mels + 2, 0.0, rate / 2)
    bins = fourier.frequencies(rate, p.n_fft)
    inside = (bins >= edges[1]) & (bins <= edges[-2])
    rows.append(
        _row(
            "mel triangles, unnormalised",
            "they add up to 1 between the first and the last centre",
            bank.sum(axis=0)[inside],
            np.ones(int(inside.sum())),
            1e-12,
        )
    )
    return rows


def librosa_version() -> str | None:
    try:
        import librosa
    except ImportError:
        return None
    return librosa.__version__


def against_librosa(
    signal: np.ndarray, rate: int, p: Parameters = Parameters()
) -> list[Row]:
    """The stages that librosa also has, with the same parameters; an empty list without librosa."""
    try:
        import librosa
    except ImportError:
        return []
    signal = np.asarray(signal, dtype=np.float64)
    options = {
        "n_fft": p.n_fft,
        "hop_length": p.hop,
        "window": "hann",
        "center": True,
        "pad_mode": "constant",
    }
    extracted = features.extract(
        signal, rate, p.n_mfcc, p.n_fft, p.hop, n_mels=p.n_mels
    )
    theirs_power = np.abs(librosa.stft(signal, **options)) ** 2
    theirs_mel = librosa.feature.melspectrogram(
        y=signal, sr=rate, power=2.0, n_mels=p.n_mels, **options
    )
    checks: list[tuple[str, str, Callable[[], object], Callable[[], object], float]] = [
        (
            "STFT",
            "librosa.stft",
            lambda: extracted.spectrum,
            lambda: librosa.stft(signal, **options),
            1e-10,
        ),
        (
            "power spectrogram",
            "|librosa.stft|^2",
            lambda: extracted.power,
            lambda: theirs_power,
            1e-10,
        ),
        (
            "Slaney mel scale",
            "librosa.hz_to_mel",
            lambda: mel.hz_to_mel(np.linspace(0, rate / 2, 101)),
            lambda: librosa.hz_to_mel(np.linspace(0, rate / 2, 101)),
            1e-12,
        ),
        (
            "HTK mel scale",
            "librosa.hz_to_mel(htk=True)",
            lambda: mel.hz_to_mel(np.linspace(0, rate / 2, 101), htk=True),
            lambda: librosa.hz_to_mel(np.linspace(0, rate / 2, 101), htk=True),
            1e-12,
        ),
        (
            "mel filter bank, Slaney",
            "librosa.filters.mel",
            lambda: mel.mel_filter_bank(rate, p.n_fft, p.n_mels),
            lambda: librosa.filters.mel(sr=rate, n_fft=p.n_fft, n_mels=p.n_mels),
            1e-6,
        ),
        (
            "mel filter bank, HTK, no norm",
            "librosa.filters.mel(htk=True, norm=None)",
            lambda: mel.mel_filter_bank(rate, p.n_fft, p.n_mels, htk=True, norm=None),
            lambda: librosa.filters.mel(
                sr=rate, n_fft=p.n_fft, n_mels=p.n_mels, htk=True, norm=None
            ),
            1e-6,
        ),
        (
            "mel energies",
            "librosa.feature.melspectrogram",
            lambda: extracted.mel,
            lambda: theirs_mel,
            1e-6,
        ),
        (
            "log mel energies, dB",
            "librosa.power_to_db",
            lambda: extracted.log_mel,
            lambda: librosa.power_to_db(theirs_mel),
            1e-6,
        ),
        (
            "MFCC",
            "librosa.feature.mfcc",
            lambda: extracted.mfcc,
            lambda: librosa.feature.mfcc(
                y=signal, sr=rate, n_mfcc=p.n_mfcc, n_mels=p.n_mels, **options
            ),
            1e-6,
        ),
        (
            "autocorrelation",
            "librosa.autocorrelate",
            lambda: pitch.autocorrelation(signal[:640]),
            lambda: librosa.autocorrelate(signal[:640]),
            1e-10,
        ),
    ]
    return [
        _row(stage, reference, ours(), theirs(), tolerance)
        for stage, reference, ours, theirs, tolerance in checks
    ]
