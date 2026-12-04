"""The recordings of Speech Commands, once tools/fetch_dataset.py has put its archives in data/.

Each archive holds one folder per word, with files such as yes/0a1b2c3d_nohash_0.wav: the eight digits are the number
of the speaker, and the last number counts the times that this person said the word. The folder _silence_ has seconds
of noise, or a whole recording of noise. Nothing is unpacked to the disk.
"""

import hashlib
import re
import tarfile
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from keyword_spotting.clips import LENGTH, NOBODY, RATE, SILENCE, Clip, Task, fit
from keyword_spotting.siblings import ROOT, wav

TRAIN = "speech-commands-validation"
TEST = "speech-commands-test"
ARCHIVES = (TRAIN, TEST)
TASK = Task(
    ("yes", "no", "up", "down", "left", "right", "on", "off", "stop", "go"),
)
_FILE = re.compile(r"([0-9a-f]{8})_nohash_\d+\.wav")


class DataError(ValueError):
    """Something is not in data/ or is not what it should be; the message says what to do."""


@dataclass(frozen=True)
class Archive:
    clips: list[Clip]
    noises: list[np.ndarray]  # recordings of noise longer than one second


def find(name: str, root: Path = ROOT) -> Path | None:
    """The fetched file of a dataset, or None."""
    files = [
        p for p in (root / "data" / name).glob("*") if p.is_file() and p.name[0] != "."
    ]
    return files[0] if files else None


def missing(names: Sequence[str] = ARCHIVES) -> list[str]:
    return [name for name in names if find(name) is None]


def fetch_hint(names: Sequence[str] = ARCHIVES) -> str:
    return (
        "From the root of the repository, outside the container (it needs the network): "
        f"uv run tools/fetch_dataset.py {' '.join(names)}"
    )


def require(name: str) -> Path:
    path = find(name)
    if path is None:
        raise DataError(f"{name} is not in data/ yet. {fetch_hint([name])}")
    return path


def official_part(file_name: str) -> str:
    """The part a file belongs to, "validation", "test" or "train", by the rule of the authors of the dataset.

    The SHA-1 of the number of the speaker, as a number modulo 2^27, gives a percentage: below 10 it is validation,
    below 20 test, and train from there on. All the files of a speaker fall in the same part.
    """
    speaker = re.sub(r"_nohash_.*$", "", Path(file_name).name)
    number = int(hashlib.sha1(speaker.encode()).hexdigest(), 16)
    percentage = (number % 2**27) * (100.0 / (2**27 - 1))
    return "validation" if percentage < 10 else "test" if percentage < 20 else "train"


def read(path: Path, limit: int | None = None) -> Archive:
    """Every clip of an archive, in the order of their names, or only the first `limit` of each word."""
    clips, noises, seen = [], [], Counter()
    with tarfile.open(path, "r|*") as archive:
        for member in archive:
            parts = Path(member.name).parts
            if not member.isfile() or len(parts) < 2 or parts[-1][-4:] != ".wav":
                continue
            word, file = parts[-2:]
            quiet = word.strip("_") == SILENCE
            match = _FILE.fullmatch(file)
            if not quiet and match is None:
                raise DataError(
                    f"{path.name}: {member.name} is not named as a recording"
                )
            word = SILENCE if quiet else word
            seen[word] += 1
            if limit is not None and seen[word] > limit:
                continue
            sound = wav.parse(archive.extractfile(member).read())
            if sound.rate != RATE:
                raise DataError(f"{path.name}: {member.name} is at {sound.rate} Hz")
            samples = sound.mono().astype(np.float32)
            if quiet and samples.shape[0] > 2 * LENGTH:
                noises.append(samples)
                continue
            speaker = NOBODY if quiet else match.group(1)
            clips.append(Clip(f"{word}/{file}", word, speaker, fit(samples)))
    return Archive(sorted(clips, key=lambda clip: clip.name), noises)


def fewer_unknown(clips: Sequence[Clip], task: Task, seed: int) -> list[Clip]:
    """The clips without most of the unknown words, so that the class is twice as large as a command on average.

    The choice is random, with the same number of clips of each unknown word as far as they go.
    """
    commands = [c for c in clips if c.word in task.commands]
    others: dict[str, list[Clip]] = {}
    for clip in clips:
        if clip.word not in (*task.commands, SILENCE):
            others.setdefault(clip.word, []).append(clip)
    if not others:
        return list(clips)
    each = max(1, round(2 * len(commands) / len(task.commands) / len(others)))
    rng = np.random.default_rng(seed)
    kept = {
        found[i].name
        for _, found in sorted(others.items())
        for i in rng.permutation(len(found))[:each]
    }
    return [c for c in clips if c.word in (*task.commands, SILENCE) or c.name in kept]
