"""Training by stochastic gradient descent: the examples of an epoch, the batches and the falling learning rate."""

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from time import perf_counter

import numpy as np

from wordvec.model import descend, gradients, losses
from wordvec.vocabulary import Encoded, NoiseTable, Vocabulary

MODELS = ("skipgram", "cbow")
CHUNK = (
    500_000  # words of the text whose examples are in memory, and shuffled, at a time
)
POINTS = 100  # of the curve of the loss


@dataclass(frozen=True)
class Settings:
    model: str = "skipgram"
    size: int = 100
    window: int = 5
    negatives: int = 5
    subsample: float = 1e-4
    epochs: int = 3
    rate: float = 0.025
    last_rate: float = 0.0001
    batch: int = 512
    seed: int = 1

    def __post_init__(self) -> None:
        if self.model not in MODELS:
            raise ValueError(
                f"the model must be one of {', '.join(MODELS)}, not {self.model!r}"
            )
        for name in ("size", "window", "negatives", "epochs", "batch"):
            if getattr(self, name) < 1:
                raise ValueError(f"the setting '{name}' must be 1 or more")


@dataclass
class Training:
    """The input vectors, which are the word vectors, the output vectors, and the curve of the loss: each point is the
    share of the training done and the mean loss of the examples measured since the point before."""

    input: np.ndarray
    output: np.ndarray
    curve: list[tuple[float, float]] = field(default_factory=list)
    examples: int = 0
    seconds: float = 0.0


def subsampled(
    text: Encoded, keep: np.ndarray, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """The words of the text that stay in this epoch, and their sentences."""
    stay = rng.random(len(text)) < keep[text.ids]
    return text.ids[stay], text.sentence[stay]


def skipgram_examples(
    ids: np.ndarray, sentence: np.ndarray, window: int, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """Every pair (centre, neighbour). The reach of each centre is drawn from 1 to `window`, so that near neighbours are
    seen more often than far ones, and it never leaves the sentence."""
    reach = rng.integers(1, window + 1, size=len(ids))
    centres, neighbours = [], []
    for distance in range(1, window + 1):
        left, right = ids[:-distance], ids[distance:]
        together = sentence[:-distance] == sentence[distance:]
        forward = together & (reach[:-distance] >= distance)
        backward = together & (reach[distance:] >= distance)
        centres += [left[forward], right[backward]]
        neighbours += [right[forward], left[backward]]
    return np.concatenate(centres), np.concatenate(neighbours)


def cbow_examples(
    ids: np.ndarray, sentence: np.ndarray, window: int, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """One example per word that has a neighbour: the neighbours in 2 * window columns, with -1 where there is none,
    and the centre."""
    n = len(ids)
    reach = rng.integers(1, window + 1, size=n)
    neighbours = np.full((n, 2 * window), -1, dtype=np.int32)
    for distance in range(1, window + 1):
        together = sentence[:-distance] == sentence[distance:]
        forward = np.flatnonzero(together & (reach[:-distance] >= distance))
        backward = np.flatnonzero(together & (reach[distance:] >= distance)) + distance
        neighbours[forward, 2 * distance - 1] = ids[forward + distance]
        neighbours[backward, 2 * distance - 2] = ids[backward - distance]
    some = (neighbours >= 0).any(axis=1)
    return neighbours[some], ids[some]


EXAMPLES = {"skipgram": skipgram_examples, "cbow": cbow_examples}


def chunks(
    ids: np.ndarray, sentence: np.ndarray, size: int = CHUNK
) -> Iterator[tuple[np.ndarray, np.ndarray]]:
    """Runs of about `size` words that end with a sentence."""
    start = 0
    while start < len(ids):
        stop = min(start + size, len(ids))
        stop = int(np.searchsorted(sentence, sentence[stop - 1], side="right"))
        yield ids[start:stop], sentence[start:stop]
        start = stop


def context_mean(
    matrix: np.ndarray, neighbours: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The mean input vector of the neighbours of each example, the mask of those that exist and their number."""
    there = neighbours >= 0
    number = there.sum(axis=1, keepdims=True).astype(matrix.dtype)
    vectors = matrix[neighbours] * there[:, :, np.newaxis]
    return vectors.sum(axis=1) / number, there, number


def step(
    state: Training,
    given: np.ndarray,
    targets: np.ndarray,
    rate: float,
    measure: bool = False,
) -> float:
    """One batch: the gradients of every example at the same point, then one step down the sum of them. `given` has the
    centre of each example (skip-gram) or a row with its neighbours (CBOW), and `targets` the word to predict followed
    by the negative words. Gives the mean loss before the step, or nan when it is not asked to measure it."""
    u = state.output[targets]
    if given.ndim == 1:
        h = state.input[given]
    else:
        h, there, number = context_mean(state.input, given)
    loss = float(losses(h, u).mean()) if measure else float("nan")
    by_h, by_u = gradients(h, u)
    if given.ndim == 1:
        descend(state.input, given, by_h, rate)
    else:
        share = np.broadcast_to(
            (by_h / number)[:, np.newaxis], (*there.shape, h.shape[1])
        )
        descend(state.input, given[there], share[there], rate)
    descend(state.output, targets.ravel(), by_u.reshape(-1, u.shape[2]), rate)
    return loss


def start(size: int, vocabulary: int, rng: np.random.Generator) -> Training:
    """Small random input vectors and output vectors at zero: every score starts at 0, and every loss at (k + 1) ln 2."""
    first = (rng.random((vocabulary, size), dtype=np.float32) - 0.5) / size
    return Training(first, np.zeros((vocabulary, size), dtype=np.float32))


def train(
    text: Encoded,
    vocabulary: Vocabulary,
    settings: Settings,
    progress: Callable[[float, Training], None] | None = None,
) -> Training:
    """Goes through the text `epochs` times. The learning rate falls in a straight line with the share of the text that
    has been read. `progress` is called with that share at each point of the curve of the loss, and its time is not counted."""
    rng = np.random.default_rng(settings.seed)
    state = start(settings.size, len(vocabulary), rng)
    keep = vocabulary.keep_probabilities(settings.subsample)
    noise = NoiseTable(vocabulary.noise_distribution())
    began, point, seen = perf_counter(), 1, []
    for epoch in range(settings.epochs):
        ids, sentence = subsampled(text, keep, rng)
        read = 0
        for part_ids, part_sentence in chunks(ids, sentence):
            given, words = EXAMPLES[settings.model](
                part_ids, part_sentence, settings.window, rng
            )
            order = rng.permutation(len(words))
            for first in range(0, len(order), settings.batch):
                at = order[first : first + settings.batch]
                begun = read + len(part_ids) * first / len(order)
                done = (epoch + begun / len(ids)) / settings.epochs
                rate = max(settings.last_rate, settings.rate * (1 - done))
                negatives = noise.draw(rng, (len(at), settings.negatives))
                targets = np.concatenate([words[at][:, np.newaxis], negatives], axis=1)
                last = first + len(at)
                measure = first // settings.batch % 10 == 0 or last == len(order)
                loss = step(state, given[at], targets, rate, measure)
                state.examples += len(at)
                if measure:
                    seen.append(loss)
                ended = read + len(part_ids) * last / len(order)
                done = (epoch + ended / len(ids)) / settings.epochs
                if seen and done * POINTS >= point:
                    state.curve.append((done, float(np.mean(seen))))
                    seen, point = [], int(done * POINTS) + 1
                    if progress:
                        paused = perf_counter()
                        progress(done, state)
                        began += perf_counter() - paused
            read += len(part_ids)
    state.seconds = perf_counter() - began
    if not np.isfinite(state.input).all():
        raise ValueError("the vectors grew without limit; use a smaller learning rate")
    return state
