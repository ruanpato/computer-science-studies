"""The charts of each stage as SVG files written at run time with matplotlib, and a page, index.md, that
sets each chart beside the formula of its stage, in LaTeX."""

from pathlib import Path

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np

from speech_signal import features, filters, fourier, mel, pitch, spectral
from speech_signal.inputs import Signal

STAGES = {
    "waveform": (
        "The waveform",
        r"x[n] = x(n / f_s), \quad n = 0, 1, \ldots, N - 1",
        "The samples as read from the file, scaled to $[-1, 1)$: a 16-bit sample $s$ becomes $s / 32768$.",
    ),
    "spectrogram": (
        "The spectrogram",
        (
            r"S[k, t] = \left| \sum_{n=0}^{N_\mathrm{fft}-1} w[n]\, x[tH + n - N_\mathrm{fft}/2]\, "
            r"e^{-2\pi i k n / N_\mathrm{fft}} \right|^2"
        ),
        (
            "Frames of $N_\\mathrm{fft}$ samples every $H$ samples, each multiplied by the Hann window "
            "$w[n] = \\tfrac12 - \\tfrac12 \\cos(2\\pi n / N_\\mathrm{fft})$ and transformed by the FFT; "
            "the colour is $10 \\log_{10} S$ in dB. Bin $k$ is the frequency $k f_s / N_\\mathrm{fft}$."
        ),
    ),
    "filters": (
        "Pre-emphasis and the filters",
        r"H(e^{i\omega}) = \frac{\sum_k b_k e^{-i\omega k}}{\sum_k a_k e^{-i\omega k}}",
        (
            "Pre-emphasis is $y[n] = x[n] - 0.97\\,x[n-1]$; the RC filters have one pole; the FIR filters are "
            "a windowed $\\operatorname{sinc}$, $h[m] = 2f\\operatorname{sinc}(2fm)\\,w[m]$."
        ),
    ),
    "mel-filter-bank": (
        "The mel filter bank",
        r"m = \begin{cases} 3f/200 & f < 1000 \\ 15 + 27 \ln(f/1000) / \ln 6.4 & f \ge 1000 \end{cases}",
        (
            "Triangles with edges evenly spaced in mels, each divided by half its base, "
            "$2 / (f_{m+1} - f_{m-1})$."
        ),
    ),
    "mfcc": (
        "Log mel energies and MFCCs",
        (
            r"c_k[t] = s_k \sum_{m=0}^{M-1} 10 \log_{10}\!\Big(\sum_j H_m[j]\, S[j, t]\Big)"
            r" \cos\frac{\pi k (2m + 1)}{2M}"
        ),
        (
            "The energy of each mel band in dB, then the orthonormal DCT-II along the bands, "
            "$s_0 = \\sqrt{1/M}$, $s_k = \\sqrt{2/M}$; the first coefficients keep the shape of the spectrum."
        ),
    ),
    "pitch": (
        "The pitch track",
        r"r[\tau] = \sum_n x[n]\, x[n + \tau], \qquad f_0 = f_s / \tau^\ast",
        (
            "$\\tau^\\ast$ is the first lag between $f_s/400$ and $f_s/60$ whose peak reaches 90% of the highest; "
            "a frame is voiced when $r[\\tau^\\ast] / r[0] \\ge 0.45$."
        ),
    ),
}


def _figure(height: float = 3.6):
    return plt.subplots(figsize=(8, height))


def _save(figure, path: Path) -> Path:
    figure.tight_layout()
    figure.savefig(path)
    plt.close(figure)
    return path


def waveform_chart(signal: Signal, path: Path) -> Path:
    figure, axes = _figure(3.0)
    t = np.arange(signal.samples.shape[0]) / signal.rate
    axes.plot(t, signal.samples, linewidth=0.6)
    axes.set_xlabel("time (s)")
    axes.set_ylabel("amplitude")
    axes.set_title(f"{signal.label}: $x[n]$ at $f_s$ = {signal.rate} Hz")
    return _save(figure, path)


def spectrogram_chart(signal: Signal, n_fft: int, hop: int, path: Path) -> Path:
    power = spectral.power_spectrogram(signal.samples, n_fft=n_fft, hop=hop)
    db = spectral.power_to_db(power)
    figure, axes = _figure()
    times = spectral.frame_times(db.shape[1], hop, signal.rate)
    mesh = axes.pcolormesh(
        times,
        fourier.frequencies(signal.rate, n_fft),
        db,
        shading="nearest",
        rasterized=True,
    )
    figure.colorbar(mesh, ax=axes, label="dB")
    axes.set_xlabel("time (s)")
    axes.set_ylabel("frequency (Hz)")
    axes.set_title(
        f"{signal.label}: $10\\log_{{10}}|X[k,t]|^2$, $N$ = {n_fft}, $H$ = {hop}"
    )
    return _save(figure, path)


def filters_chart(rate: int, path: Path) -> Path:
    cutoff = rate / 8
    designs = [
        ("pre-emphasis, a = 0.97", np.array([1.0, -0.97]), np.array([1.0])),
        (f"RC low-pass, {cutoff:g} Hz", *filters.one_pole_low_pass(cutoff, rate)),
        (f"RC high-pass, {cutoff:g} Hz", *filters.one_pole_high_pass(cutoff, rate)),
        (
            f"FIR low-pass, 101 taps, {cutoff:g} Hz",
            filters.fir(101, cutoff, rate),
            np.array([1.0]),
        ),
        (
            f"FIR high-pass, 101 taps, {cutoff:g} Hz",
            filters.fir(101, cutoff, rate, "high"),
            np.array([1.0]),
        ),
    ]
    figure, axes = _figure()
    for label, b, a in designs:
        w, response = filters.frequency_response(b, a, 1024)
        axes.plot(
            w * rate / (2 * np.pi),
            20 * np.log10(np.maximum(np.abs(response), 1e-6)),
            label=label,
        )
    axes.set_ylim(-80, 10)
    axes.set_xlabel("frequency (Hz)")
    axes.set_ylabel("gain (dB)")
    axes.set_title(r"$|H(e^{i\omega})|$ in dB")
    axes.legend(fontsize="small")
    return _save(figure, path)


def mel_chart(rate: int, n_fft: int, n_mels: int, path: Path) -> Path:
    bank = mel.mel_filter_bank(rate, n_fft, n_mels)
    hz = fourier.frequencies(rate, n_fft)
    figure, axes = _figure(3.2)
    for row in bank:
        axes.plot(hz, row, linewidth=0.8)
    axes.set_xlabel("frequency (Hz)")
    axes.set_ylabel("weight")
    axes.set_title(f"{n_mels} Slaney-normalised mel filters on {n_fft // 2 + 1} bins")
    return _save(figure, path)


def mfcc_chart(extracted: features.Features, label: str, path: Path) -> Path:
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(8, 5.6), sharex=True)
    times = spectral.frame_times(extracted.frames, extracted.hop, extracted.rate)
    mesh = top.pcolormesh(
        times,
        np.arange(extracted.log_mel.shape[0]),
        extracted.log_mel,
        shading="nearest",
        rasterized=True,
    )
    figure.colorbar(mesh, ax=top, label="dB")
    top.set_ylabel("mel band")
    top.set_title(f"{label}: log mel energies and MFCCs")
    limit = np.max(np.abs(extracted.mfcc[1:])) if extracted.mfcc.shape[0] > 1 else 1.0
    mesh = bottom.pcolormesh(
        times,
        np.arange(extracted.mfcc.shape[0]),
        extracted.mfcc,
        shading="nearest",
        rasterized=True,
        cmap="coolwarm",
        vmin=-limit,
        vmax=limit,
    )
    figure.colorbar(mesh, ax=bottom, label="value (c0 off scale)")
    bottom.set_ylabel("coefficient k")
    bottom.set_xlabel("time (s)")
    return _save(figure, path)


def pitch_chart(signal: Signal, path: Path) -> Path:
    found = pitch.estimate(signal.samples, signal.rate)
    figure, axes = _figure(3.2)
    voiced = found.voiced
    axes.plot(
        found.times[voiced], found.f0[voiced], ".", markersize=3, label="voiced frames"
    )
    axes.set_ylim(50, 420)
    axes.set_xlim(0, signal.duration)
    axes.set_xlabel("time (s)")
    axes.set_ylabel("$f_0$ (Hz)")
    median = found.median()
    axes.set_title(
        f"{signal.label}: median $f_0$ = {median:.1f} Hz"
        if median
        else f"{signal.label}: no voiced frame"
    )
    axes.legend(fontsize="small")
    return _save(figure, path)


def write_plots(
    signal: Signal,
    folder: str | Path,
    n_fft: int = 512,
    hop: int = 128,
    n_mels: int = 40,
) -> list[Path]:
    """The six charts of the signal and index.md, which shows each beside its formula."""
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams["svg.hashsalt"] = "speech-signal"
    plt.rcParams["svg.fonttype"] = "none"
    extracted = features.extract(
        signal.samples, signal.rate, n_fft=n_fft, hop=hop, n_mels=n_mels
    )
    paths = [
        waveform_chart(signal, out / "waveform.svg"),
        spectrogram_chart(signal, n_fft, hop, out / "spectrogram.svg"),
        filters_chart(signal.rate, out / "filters.svg"),
        mel_chart(signal.rate, n_fft, n_mels, out / "mel-filter-bank.svg"),
        mfcc_chart(extracted, signal.label, out / "mfcc.svg"),
        pitch_chart(signal, out / "pitch.svg"),
    ]
    lines = [
        f"# {signal.label}",
        "",
        f"{signal.rate} Hz, {signal.duration:.3f} s, $N_\\mathrm{{fft}}$ = {n_fft}, $H$ = {hop}.",
        "",
    ]
    for name, (title, formula, words) in STAGES.items():
        lines += [
            f"## {title}",
            "",
            "$$",
            formula,
            "$$",
            "",
            words,
            "",
            f"![{title}]({name}.svg)",
            "",
        ]
    index = out / "index.md"
    index.write_text("\n".join(lines), encoding="utf-8")
    return [*paths, index]
