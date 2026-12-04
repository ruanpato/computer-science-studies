"""A clip is one second of sound with the word that was said, and who said it; a task says which words are commands.

The classes of a task are its commands, then "unknown", for every other word, and "silence", for nobody speaking.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

import numpy as np

RATE = 16_000
LENGTH = RATE  # one second
UNKNOWN = "unknown"
SILENCE = "silence"
NOBODY = ""  # the speaker of a clip of silence


@dataclass(frozen=True)
class Clip:
    name: str
    word: str  # what was said, or SILENCE
    speaker: str  # who said it, or NOBODY
    samples: np.ndarray  # float32 in [-1, 1), LENGTH samples


@dataclass(frozen=True)
class Task:
    commands: tuple[str, ...]

    @property
    def classes(self) -> tuple[str, ...]:
        return (*self.commands, UNKNOWN, SILENCE)

    def label(self, word: str) -> int:
        """The number of the class of a word: any word that is not a command is unknown."""
        if word == SILENCE:
            return len(self.commands) + 1
        if word in self.commands:
            return self.commands.index(word)
        return len(self.commands)

    def labels(self, clips: Iterable[Clip]) -> np.ndarray:
        return np.array([self.label(clip.word) for clip in clips], dtype=int)


def fit(samples: np.ndarray) -> np.ndarray:
    """Exactly one second: a short sound is centred between zeros, and a long one keeps its loudest second.

    The loudest second is the window with the most energy, sum x[n]^2, found with a running sum.
    """
    samples = np.asarray(samples, dtype=np.float32)
    extra = LENGTH - samples.shape[0]
    if extra >= 0:
        return np.pad(samples, (extra // 2, extra - extra // 2))
    energy = np.concatenate([[0.0], np.cumsum(samples.astype(np.float64) ** 2)])
    start = int(np.argmax(energy[LENGTH:] - energy[:-LENGTH]))
    return samples[start : start + LENGTH]


def speakers(clips: Iterable[Clip]) -> set[str]:
    return {clip.speaker for clip in clips} - {NOBODY}


def split_speakers(
    clips: Sequence[Clip], share: float, seed: int
) -> tuple[list[Clip], list[Clip]]:
    """Two parts with no speaker in common: about `share` of the speakers go to the second one.

    The clips of silence have no speaker; every k-th of them goes to the second part, with k = 1 / share.
    """
    people = sorted(speakers(clips))
    rng = np.random.default_rng(seed)
    count = max(1, round(share * len(people)))
    chosen = {people[i] for i in rng.permutation(len(people))[:count]}
    step = max(2, round(1 / share))
    first, second, quiet = [], [], 0
    for clip in clips:
        if clip.speaker == NOBODY:
            quiet += 1
            (second if quiet % step == 0 else first).append(clip)
        else:
            (second if clip.speaker in chosen else first).append(clip)
    return first, second
