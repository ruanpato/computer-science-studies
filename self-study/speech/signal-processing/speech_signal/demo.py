"""A scripted session: scenes with synthetic sounds whose answers are known, the recordings of the dataset
when they are in data/, the comparison with the references and the charts.

It stops with exit status 1 at the first check that fails.
"""

from pathlib import Path
from typing import TextIO
from xml.etree import ElementTree

import numpy as np

from speech_signal import features, filters, fourier, pitch, spectral, synth
from speech_signal.inputs import (
    DIGITS,
    Signal,
    dataset_file,
    dataset_name,
    fetch_hint,
    load,
)
from speech_signal.terminal import Style

RATE = synth.RATE
N_FFT = 512
HOP = 128


def play(out: TextIO, style: Style, plots: str | Path = "build/demo") -> int:
    from speech_signal.cli import (
        comparison_report,
        mfcc_report,
        pitch_report,
        spectrogram_report,
    )

    scene = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)

    def say(text: str) -> None:
        print(f"   {text}", file=out)

    def show(lines: list[str]) -> None:
        for line in lines:
            print(f"   {line}", file=out)
        print(file=out)

    def check(ok: bool, text: str) -> bool:
        print(
            style.green(f"   checked: {text}")
            if ok
            else style.red(f"   FAILED: {text}"),
            file=out,
        )
        print(file=out)
        return bool(ok)

    def inner_frames(count: int, length: int) -> slice:
        """The frames of a centred STFT that lie wholly inside a signal of `length` samples."""
        first = (N_FFT // 2 + HOP - 1) // HOP
        last = (length - N_FFT // 2) // HOP
        return slice(first, min(last + 1, count))

    title("Dona Zuleica's kettle whistles at 2000 Hz")
    say(
        "A sine of f Hz in frames of N samples lands on bin k = f N / f_s = 2000 * 512 / 16000 = 64."
    )
    kettle = Signal("synth:kettle", RATE, synth.SIGNALS["kettle"].make())
    show(spectrogram_report(kettle, N_FFT, HOP, "hann", style)[:3])
    power = spectral.power_spectrogram(kettle.samples, n_fft=N_FFT, hop=HOP)
    peaks = np.argmax(
        power[:, inner_frames(power.shape[1], kettle.samples.shape[0])], axis=0
    )
    if not check(
        bool(np.all(peaks == 64)),
        f"every frame inside the signal ({peaks.size}) peaks at bin 64, 2000 Hz",
    ):
        return 1

    title("Uncle Juca's slide whistle sweeps from 300 to 3000 Hz in 1.5 s")
    say(
        "In a linear chirp the frequency at time t is f0 + (f1 - f0) t / T; the spectrogram draws that line."
    )
    whistle = Signal("synth:slide-whistle", RATE, synth.SIGNALS["slide-whistle"].make())
    show(spectrogram_report(whistle, N_FFT, HOP, "hann", style)[3:-1])
    power = spectral.power_spectrogram(whistle.samples, n_fft=N_FFT, hop=HOP)
    inside = inner_frames(power.shape[1], whistle.samples.shape[0])
    t = np.arange(power.shape[1])[inside] * HOP / RATE
    expected = (300.0 + 2700.0 * t / 1.5) * N_FFT / RATE
    error = np.abs(np.argmax(power[:, inside], axis=0) - expected)
    if not check(
        bool(error.max() <= 1.0),
        f"in each of the {t.size} inner frames the peak is within one bin ({RATE / N_FFT:g} Hz) of the "
        f"expected frequency; the largest gap is {error.max():.2f} bins",
    ):
        return 1
    rebuilt = spectral.istft(
        spectral.stft(whistle.samples, N_FFT, HOP), HOP, length=whistle.samples.shape[0]
    )
    if not check(
        bool(np.max(np.abs(rebuilt - whistle.samples)) < 1e-12),
        "the inverse STFT gives the whistle back, to within 1e-12",
    ):
        return 1

    title("Geladão, the old fridge, hums at 60 Hz while a radio plays 440 Hz")
    say(
        "A FIR high-pass at 200 Hz (201 taps, Hamming window) removes the hum and keeps the radio;"
    )
    say(
        "pre-emphasis, y[n] = x[n] - 0.97 x[n-1], turns 0 Hz down and lifts the Nyquist frequency."
    )
    fridge = synth.SIGNALS["fridge"].make()
    h = filters.fir(201, 200.0, RATE, "high")
    cleaned = filters.lfilter(h, [1.0], fridge)
    spectrum_before = np.abs(
        fourier.rfft(fridge[4000:12000] * spectral.window("hann", 8000))
    )
    spectrum_after = np.abs(
        fourier.rfft(cleaned[4000:12000] * spectral.window("hann", 8000))
    )
    hum = 60 * 8000 // RATE  # bin 30 of 8000 samples is 60 Hz
    radio = 440 * 8000 // RATE
    hum_drop = 20 * np.log10(spectrum_before[hum] / spectrum_after[hum])
    radio_change = 20 * np.log10(spectrum_after[radio] / spectrum_before[radio])
    emphasis_low = filters.gain_db([1.0, -0.97], [1.0], 0.0, RATE)
    emphasis_high = filters.gain_db([1.0, -0.97], [1.0], RATE / 2, RATE)
    show(
        [
            f"hum at 60 Hz:       {hum_drop:6.1f} dB lower after the high-pass",
            f"radio at 440 Hz:    {radio_change:+6.2f} dB",
            f"pre-emphasis gain:  {emphasis_low:6.1f} dB at 0 Hz, {emphasis_high:+.2f} dB at {RATE // 2} Hz",
        ]
    )
    if not check(
        hum_drop > 40
        and abs(radio_change) < 0.1
        and abs(emphasis_low - 20 * np.log10(0.03)) < 1e-9
        and abs(emphasis_high - 20 * np.log10(1.97)) < 1e-9,
        "the hum falls by more than 40 dB, the radio changes by less than 0.1 dB, and pre-emphasis has "
        "gain |1 - 0.97| = 0.03 at 0 Hz and |1 + 0.97| = 1.97 at the Nyquist frequency",
    ):
        return 1

    title("Bip-Bop, the kitchen robot, says 'aah' at 120 Hz")
    say(
        "Pulses at 120 Hz through three resonators, the formants near 730, 1090 and 2440 Hz of an 'aah'."
    )
    robot = Signal("synth:robot", RATE, synth.SIGNALS["robot"].make())
    show(pitch_report(robot, 60.0, 400.0, style)[:2])
    found = pitch.estimate(robot.samples, RATE)
    extracted = features.extract(robot.samples, RATE, n_mfcc=40, n_fft=N_FFT, hop=HOP)
    show(mfcc_report(robot, features.extract(robot.samples, RATE), False, style)[:6])
    strongest = fourier.frequencies(RATE, N_FFT)[np.argmax(extracted.power.sum(axis=1))]
    back = features.dct_matrix(40).T @ extracted.mfcc
    ok = (
        abs(found.median() - 120.0) < 1.0
        and found.voiced.mean() > 0.9
        and 600 <= strongest <= 850
        and np.max(np.abs(back - extracted.log_mel)) < 1e-9
        and abs(extracted.mfcc[0].mean() - np.sqrt(40) * extracted.log_mel.mean())
        < 1e-9
    )
    if not check(
        ok,
        f"the pitch is 120 Hz within 1 Hz ({found.median():.2f}); the strongest bin, {strongest:g} Hz, lies in "
        "the first formant; the 40 coefficients give the log mel energies back by the transposed DCT, "
        "and c0 is sqrt(40) times their mean",
    ):
        return 1

    title("Bip-Bop asks 'aah?', its pitch rising from 110 to 180 Hz")
    question = Signal(
        "synth:robot-question", RATE, synth.SIGNALS["robot-question"].make()
    )
    show(pitch_report(question, 80.0, 200.0, style))
    track = pitch.estimate(question.samples, RATE)
    voiced = track.f0[track.voiced]
    expected = 110.0 + 70.0 * track.times[track.voiced] / 1.2
    gap = np.max(np.abs(voiced - expected))
    if not check(
        bool(gap < 3.0),
        f"each voiced frame is within 3 Hz of the glide 110 + 70 t / 1.2 Hz; the largest gap is {gap:.2f} Hz",
    ):
        return 1

    title(
        "Six spoken digits from the Free Spoken Digit Dataset, six speakers, at 8 kHz"
    )
    fetched = [digit for digit in DIGITS if dataset_file(digit)]
    if not fetched:
        say("The recordings are not in data/ yet, so this scene is skipped.")
        say(fetch_hint())
        print(file=out)
    else:
        rows = []
        for digit in fetched:
            recording = load(f"fsdd:{digit}")
            coefficients = features.mfcc(
                recording.samples, recording.rate, n_fft=256, hop=64
            )
            track = pitch.estimate(recording.samples, recording.rate)
            rows.append((digit, recording, coefficients, track))
        show(
            [
                style.bold(
                    f"{'recording':<14}{'rate':>6}{'seconds':>9}{'frames':>8}{'voiced':>8}{'median f0':>11}"
                )
            ]
            + [
                f"{dataset_name(digit):<14}{r.rate:>6}{r.duration:>9.3f}{c.shape[1]:>8}"
                f"{t.voiced.mean():>8.0%}{t.median():>9.1f} Hz"
                for digit, r, c, t in rows
            ]
        )
        ok = all(
            c.shape == (13, 1 + r.samples.shape[0] // 64) and np.all(np.isfinite(c))
            for _, r, c, _ in rows
        )
        ok = ok and all(t.voiced.any() and 60 <= t.median() <= 400 for *_, t in rows)
        if not check(
            ok,
            f"each of the {len(rows)} recordings gives 13 finite MFCCs per frame, 1 + N / 64 frames, and voiced "
            "frames with a median pitch between 60 and 400 Hz",
        ):
            return 1

    title("Each stage against the references, on Bip-Bop's 'aah'")
    lines, passed = comparison_report(robot, style)
    show(lines[1:])
    if not check(
        passed, "every stage agrees with its reference within the tolerance of its row"
    ):
        return 1

    title("The charts of each stage, with the formulas beside them")
    try:
        from speech_signal.plots import write_plots
    except ImportError:
        say("matplotlib is not installed, so the charts are skipped.")
        print(file=out)
    else:
        paths = write_plots(robot, plots)
        for path in paths:
            say(f"wrote {path}")
        svgs = [path for path in paths if path.suffix == ".svg"]
        roots = [ElementTree.parse(path).getroot().tag for path in svgs]
        if not check(
            len(svgs) == 6 and all(tag.endswith("svg") for tag in roots),
            f"six SVG files and index.md in {plots}",
        ):
            return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
