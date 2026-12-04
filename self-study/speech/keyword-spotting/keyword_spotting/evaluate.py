"""Accuracy, the confusion matrix and an interval that resamples speakers."""

from collections import defaultdict
from collections.abc import Sequence

import numpy as np

from keyword_spotting.clips import NOBODY, Clip


def confusion(labels: np.ndarray, predictions: np.ndarray, classes: int) -> np.ndarray:
    """C[i, j], how many clips of class i were taken for class j."""
    matrix = np.zeros((classes, classes), dtype=int)
    np.add.at(matrix, (labels, predictions), 1)
    return matrix


def accuracy(matrix: np.ndarray) -> float:
    return float(np.trace(matrix) / matrix.sum())


def majority(train_labels: np.ndarray, labels: np.ndarray) -> float:
    """The accuracy of always answering the most frequent class of the training set."""
    return float(np.mean(labels == np.bincount(train_labels).argmax()))


def per_class(matrix: np.ndarray) -> list[tuple[float, float]]:
    """Recall (how much of the class was found) and precision (how much of the answer was right) of each class."""
    right = np.diag(matrix).astype(float)
    said, real = matrix.sum(axis=0), matrix.sum(axis=1)
    recall = np.divide(right, real, out=np.full_like(right, np.nan), where=real > 0)
    precision = np.divide(right, said, out=np.full_like(right, np.nan), where=said > 0)
    return list(zip(recall.tolist(), precision.tolist(), strict=True))


def speaker_interval(
    clips: Sequence[Clip], correct: np.ndarray, rounds: int = 2000, seed: int = 0
) -> tuple[float, float]:
    """A 95% bootstrap interval of the accuracy that draws whole speakers with replacement.

    The clips of one person are right or wrong together more often than those of different people, so drawing
    clips would give an interval that is too narrow. A clip of silence counts as a person of its own.
    """
    groups: dict[str, list[bool]] = defaultdict(list)
    for clip, ok in zip(clips, correct, strict=True):
        key = clip.name if clip.speaker == NOBODY else clip.speaker
        groups[key].append(bool(ok))
    right = np.array([sum(g) for g in groups.values()], dtype=float)
    size = np.array([len(g) for g in groups.values()], dtype=float)
    rng = np.random.default_rng(seed)
    drawn = rng.multinomial(len(size), np.full(len(size), 1 / len(size)), size=rounds)
    low, high = np.percentile(drawn @ right / (drawn @ size), [2.5, 97.5])
    return float(low), float(high)


def by_word(
    clips: Sequence[Clip], labels: np.ndarray, predictions: np.ndarray, label: int
) -> list[tuple[str, int, int, int | None]]:
    """For the words of one class: the word, its clips, how many were missed, and the class it was taken for most."""
    found: dict[str, list[int]] = defaultdict(list)
    for clip, real, said in zip(clips, labels, predictions, strict=True):
        if real == label:
            found[clip.word].append(int(said))
    rows = []
    for word, answers in found.items():
        wrong = [a for a in answers if a != label]
        usual = int(np.bincount(wrong).argmax()) if wrong else None
        rows.append((word, len(answers), len(wrong), usual))
    return sorted(rows, key=lambda row: (-row[2] / row[1], row[0]))
