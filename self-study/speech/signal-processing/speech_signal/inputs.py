"""Where a signal comes from: a WAV file, a synthetic signal or a recording of the dataset.

path/to/file.wav    a WAV file
synth:<name>        a synthetic signal of speech_signal.synth (synth:robot, synth:kettle, ...)
fsdd:<digit>        the recording of that spoken digit from the Free Spoken Digit Dataset, once fetched
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from speech_signal import wav
from speech_signal.synth import SIGNALS

DIGITS = (0, 2, 3, 5, 7, 9)


class InputError(ValueError):
    """An input that cannot be loaded; the message says what to do."""


@dataclass(frozen=True)
class Signal:
    label: str
    rate: int
    samples: np.ndarray  # mono, floats in [-1, 1)
    source: wav.Wav | None = None  # the file, when it came from one

    @property
    def duration(self) -> float:
        return self.samples.shape[0] / self.rate


def repository_root(start: Path | None = None) -> Path | None:
    """The folder above this one that holds datasets.toml, or None outside the repository."""
    here = (start or Path(__file__)).resolve()
    for folder in (here, *here.parents):
        if (folder / "datasets.toml").is_file():
            return folder
    return None


def dataset_name(digit: int) -> str:
    return f"fsdd-digit-{digit}"


def dataset_file(digit: int, root: Path | None = None) -> Path | None:
    """The fetched WAV file of a digit, or None when it is not in data/ yet."""
    root = root or repository_root()
    if root is None:
        return None
    files = sorted((root / "data" / dataset_name(digit)).glob("*.wav"))
    return files[0] if files else None


def fetch_hint(digits: tuple[int, ...] = DIGITS) -> str:
    names = " ".join(dataset_name(digit) for digit in digits)
    return (
        "From the root of the repository, outside the container (it needs the network): "
        f"uv run tools/fetch_dataset.py {names}"
    )


def load(spec: str) -> Signal:
    if spec.startswith("synth:"):
        name = spec.removeprefix("synth:")
        if name not in SIGNALS:
            raise InputError(
                f"no synthetic signal {name!r}; the names are {', '.join(SIGNALS)}"
            )
        synthetic = SIGNALS[name]
        return Signal(spec, synthetic.rate, synthetic.make())
    if spec.startswith("fsdd:"):
        text = spec.removeprefix("fsdd:")
        if not text.isdigit() or int(text) not in DIGITS:
            raise InputError(
                f"fsdd:{text}: the registered digits are {', '.join(map(str, DIGITS))}"
            )
        path = dataset_file(int(text))
        if path is None:
            raise InputError(
                f"{dataset_name(int(text))} is not in data/ yet. {fetch_hint((int(text),))}"
            )
        return _from_file(path, dataset_name(int(text)))
    path = Path(spec)
    if not path.is_file():
        raise InputError(
            f"{spec}: no such file. Give a WAV file, synth:<name> ({', '.join(SIGNALS)}) "
            f"or fsdd:<digit> ({', '.join(map(str, DIGITS))})"
        )
    return _from_file(path, path.name)


def _from_file(path: Path, label: str) -> Signal:
    try:
        source = wav.read(path)
    except wav.WavError as error:
        raise InputError(f"{label}: {error}") from error
    if source.frames == 0:
        raise InputError(f"{label}: the file has no samples")
    return Signal(label, source.rate, source.mono(), source)
