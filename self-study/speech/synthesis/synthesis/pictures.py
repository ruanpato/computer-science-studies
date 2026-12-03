"""The spectrograms of the same sentence by each voice, one under the other, in the terminal or in an SVG file."""

from pathlib import Path

from synthesis import data
from synthesis.engines import Speech
from synthesis.siblings import audio, signal_terminal, spectral

N_FFT = 512
HOP = 128
TOP = 8000.0


def _db(speech: Speech):
    """At 16 kHz, so that every voice has the same 8 kHz of height."""
    heard = audio.convert(speech.samples, speech.rate)
    power = spectral.power_spectrogram(heard.floats, n_fft=N_FFT, hop=HOP)
    return spectral.power_to_db(power)


def text(voices: dict[str, Speech], width: int = 72, height: int = 10) -> list[str]:
    """Every picture has the same scale of time: a faster voice gets a narrower one."""
    longest = max(speech.seconds for speech in voices.values())
    lines = []
    for name, speech in voices.items():
        columns = max(round(width * speech.seconds / longest), 1)
        lines.append(f"{name}, {speech.seconds:.2f} s")
        lines += signal_terminal.spectrogram(_db(speech), TOP, columns, height)
        lines.append("")
    return lines[:-1]


def svg(voices: dict[str, Speech], title: str, path: Path) -> Path:
    try:
        import matplotlib
    except ImportError as error:
        raise data.DataError(
            "an SVG file needs matplotlib; without --svg the picture is text"
        ) from error

    matplotlib.use("svg")
    import matplotlib.pyplot as plt

    figure, axes = plt.subplots(
        len(voices),
        1,
        figsize=(9, 1.8 * len(voices) + 0.8),
        sharex=True,
        squeeze=False,
    )
    for axis, (name, speech) in zip(axes[:, 0], voices.items(), strict=True):
        db = _db(speech)
        top = float(db.max())
        axis.imshow(
            db,
            origin="lower",
            aspect="auto",
            extent=(0.0, speech.seconds, 0.0, TOP / 1000),
            vmin=top - 70,
            vmax=top,
            cmap="magma",
        )
        axis.set_ylabel("kHz")
        axis.set_title(name, loc="left", fontsize=10)
    axes[0, 0].set_xlim(0, max(speech.seconds for speech in voices.values()))
    axes[-1, 0].set_xlabel("time (s)")
    figure.suptitle(title, fontsize=11)
    figure.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path)
    plt.close(figure)
    return path
