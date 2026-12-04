"""The two sources of clips, whistles and speech, each split into training, validation and test speakers."""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from keyword_spotting import speech, whistles
from keyword_spotting.augment import coloured, copies, slice_of
from keyword_spotting.clips import NOBODY, SILENCE, Clip, Task, speakers, split_speakers
from keyword_spotting.mfccs import Recipe, Scaler

WHISTLES = "whistles"
SPEECH = "speech"
SOURCES = (WHISTLES, SPEECH)
INVENTED = 9


@dataclass(frozen=True)
class Sets:
    source: str
    task: Task
    train: list[Clip]
    validation: list[Clip]
    test: list[Clip]
    noises: list[np.ndarray]  # for the changed copies of the training set
    other_noises: list[np.ndarray]  # for the noisy version of the test set

    def __post_init__(self) -> None:
        parts = [speakers(p) for p in (self.train, self.validation, self.test)]
        if parts[0] & parts[1] or parts[0] & parts[2] or parts[1] & parts[2]:
            raise ValueError("the same speaker is in two of the three sets")


def whistle_sets(people: tuple[int, int, int] = (24, 8, 24), takes: int = 2) -> Sets:
    """Invented neighbours: the first ones for training, then those for validation and those for the test."""
    first, second, third = people
    ends = (first, first + second, first + second + third)
    ranges = (range(ends[0]), range(*ends[:2]), range(*ends[1:]))
    train, validation, test = (whistles.neighbourhood(r, takes) for r in ranges)
    return Sets(
        WHISTLES,
        whistles.TASK,
        train,
        validation,
        test,
        [c.samples for c in train if c.word == SILENCE],
        [c.samples for c in test if c.word == SILENCE],
    )


def rooms(noises: Sequence[np.ndarray], count: int, seed: int) -> list[Clip]:
    """Clips of silence for training: random seconds of the noises, at levels from -70 to -20 dB of the full scale."""
    rng = np.random.default_rng(seed)
    clips = []
    for i in range(count):
        noise = slice_of(noises[int(rng.integers(len(noises)))], rng)
        level = 10 ** (rng.uniform(-70, -20) / 20)
        samples = level * noise / max(float(np.sqrt(np.mean(noise**2))), 1e-9)
        clips.append(
            Clip(f"{SILENCE}/{i:04d}", SILENCE, NOBODY, samples.astype(np.float32))
        )
    return clips


def speech_sets(seed: int = 1, limit: int | None = None) -> Sets:
    """Speech Commands: the validation archive for training and validation, the test archive for the test.

    The speakers of the validation archive are split again, and 15% of them choose the epoch. That archive has one
    recording of noise, and the noises of the training are that one and INVENTED synthetic ones, from white to brown.
    limit keeps only the first recordings of each word.
    """
    learned = speech.read(speech.require(speech.TRAIN), limit)
    test = speech.read(speech.require(speech.TEST), limit)
    task = speech.TASK
    chosen = speech.fewer_unknown(learned.clips, task, seed)
    each = sum(c.word in task.commands for c in chosen) // len(task.commands)
    rng = np.random.default_rng(seed)
    slopes = np.linspace(0, 2, INVENTED)
    noises = learned.noises + [coloured(10, float(slope), rng) for slope in slopes]
    clips = [c for c in chosen if c.word != SILENCE] + rooms(noises, each, seed)
    train, validation = split_speakers(clips, 0.15, seed)
    return Sets(
        SPEECH,
        task,
        train,
        validation,
        test.clips,
        noises,
        [c.samples for c in test.clips if c.word == SILENCE],
    )


def load(source: str) -> Sets:
    return whistle_sets() if source == WHISTLES else speech_sets()


@dataclass(frozen=True)
class Prepared:
    """The standardised matrices and the labels of the training and the validation speakers."""

    scaler: Scaler
    train: np.ndarray
    train_labels: np.ndarray
    validation: np.ndarray
    validation_labels: np.ndarray


def prepare(sets: Sets, recipe: Recipe, changed: int = 0, seed: int = 1) -> Prepared:
    """The training set, with `changed` copies of it moved in time and mixed with noise."""
    matrices = [recipe.matrices(sets.train)]
    for copy in copies(sets.train, sets.noises, changed, seed):
        matrices.append(recipe.matrices(copy))
    train = np.concatenate(matrices)
    scaler = Scaler.of(train)
    return Prepared(
        scaler,
        scaler.apply(train),
        np.tile(sets.task.labels(sets.train), 1 + changed),
        scaler.apply(recipe.matrices(sets.validation)),
        sets.task.labels(sets.validation),
    )
