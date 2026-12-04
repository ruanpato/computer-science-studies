"""Commands in a sound that goes on: a window of one second that moves by a tenth, and a rule to say each once."""

from collections import deque
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass

import numpy as np

from keyword_spotting.clips import LENGTH, RATE
from keyword_spotting.model import Spotter

STEP = RATE // 10


@dataclass(frozen=True)
class Rule:
    """When a command is announced.

    The probabilities of the last `windows` windows are averaged. A command whose average reaches `threshold` is
    announced, unless something was announced less than `rest` seconds before.
    """

    threshold: float = 0.7
    windows: int = 3
    rest: float = 1.0


@dataclass(frozen=True)
class Moment:
    time: float  # the middle of the window, in seconds
    probabilities: np.ndarray  # averaged over the last windows
    command: str | None  # what is announced now


def chunks(samples: np.ndarray, size: int = STEP) -> Iterator[np.ndarray]:
    """A recording in pieces, with half a second of zeros at both ends, so that its first and last words are whole."""
    samples = np.pad(samples, LENGTH // 2)
    for start in range(0, samples.shape[0], size):
        yield samples[start : start + size]


def listen(
    spotter: Spotter,
    sound: Iterable[np.ndarray],
    rule: Rule | None = None,
    delay: float = LENGTH / 2 / RATE,
) -> Iterator[Moment]:
    """One moment for each step of a sound that arrives in pieces of any size, from the first whole second on.

    delay is the time of the middle of the first window: 0.5 s, or 0 for a recording that `chunks` padded.
    """
    rule = rule or Rule()
    waiting = np.empty(0, dtype=np.float32)
    recent: deque[np.ndarray] = deque(maxlen=rule.windows)
    last, start = -np.inf, 0
    commands = spotter.task.commands
    for piece in sound:
        waiting = np.concatenate([waiting, np.asarray(piece, dtype=np.float32)])
        while waiting.shape[0] >= LENGTH:
            recent.append(spotter.probabilities(waiting[:LENGTH]))
            mean = np.mean(recent, axis=0)
            time = start / RATE + delay
            best = int(mean.argmax())
            said = None
            if (
                best < len(commands)
                and len(recent) == rule.windows
                and mean[best] >= rule.threshold
                and time - last >= rule.rest
            ):
                said, last = commands[best], time
            yield Moment(time, mean, said)
            waiting = waiting[STEP:]
            start += STEP


@dataclass(frozen=True)
class Score:
    """Commands that were said: announced right, announced as another one, or missed; and announcements of nothing."""

    right: int
    wrong: int
    missed: int
    false: int


def score(
    said: Sequence[tuple[float, str]],
    announced: Sequence[tuple[float, str]],
    tolerance: float = 0.75,
) -> Score:
    """Each command with the first free announcement within the tolerance of it, in the order of time."""
    free = sorted(announced)
    right = wrong = 0
    for time, word in sorted(said):
        near = [a for a in free if abs(a[0] - time) <= tolerance]
        if near:
            free.remove(near[0])
            right += near[0][1] == word
            wrong += near[0][1] != word
    return Score(right, wrong, len(said) - right - wrong, len(free))
