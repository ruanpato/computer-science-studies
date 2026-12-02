"""Measuring a tagger: accuracy on all, known and unknown words, the confusion matrix, and the comparisons."""

from collections import Counter
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, field, replace
from typing import NamedTuple, Protocol

import numpy as np

from postag.corpus import Sentence, words_of
from postag.lexicon import Lexicon
from postag.tagger import HmmTagger, MostFrequentTag, Settings, Tagged


class Tagger(Protocol):
    lexicon: Lexicon

    @property
    def name(self) -> str: ...

    def tag(self, words: Sequence[str]) -> Tagged: ...


class Scores(NamedTuple):
    tag: str
    count: int
    precision: float
    recall: float
    f1: float


@dataclass
class Report:
    """What a tagger got right and wrong. matrix[i, j] counts words of tag i that were tagged j."""

    tags: tuple[str, ...]
    matrix: np.ndarray
    known: tuple[int, int]  # right, total
    unknown: tuple[int, int]
    sentences: tuple[int, int]  # with every tag right, total
    examples: dict[tuple[str, str], Counter[str]] = field(default_factory=dict)

    @property
    def total(self) -> int:
        return int(self.matrix.sum())

    @property
    def accuracy(self) -> float:
        return float(np.trace(self.matrix)) / self.total

    @property
    def known_accuracy(self) -> float:
        return self.known[0] / self.known[1] if self.known[1] else float("nan")

    @property
    def unknown_accuracy(self) -> float:
        return self.unknown[0] / self.unknown[1] if self.unknown[1] else float("nan")

    @property
    def sentence_accuracy(self) -> float:
        return self.sentences[0] / self.sentences[1]

    def scores(self) -> list[Scores]:
        """Precision, recall and F1 of each tag; a tag never given has precision 0."""
        rows = []
        for i, tag in enumerate(self.tags):
            right, real, given = (
                int(self.matrix[i, i]),
                int(self.matrix[i].sum()),
                int(self.matrix[:, i].sum()),
            )
            precision = right / given if given else 0.0
            recall = right / real if real else 0.0
            f1 = 2 * right / (real + given) if real + given else 0.0
            rows.append(Scores(tag, real, precision, recall, f1))
        return rows

    def confusions(self, top: int) -> list[tuple[str, str, int, list[str]]]:
        """The most frequent mistakes: the real tag, the one given, how many, and the words seen most in them."""
        ranked = sorted(
            self.examples.items(), key=lambda item: (-item[1].total(), item[0])
        )
        return [
            (
                real,
                given,
                words.total(),
                [w for w, _ in sorted(words.items(), key=lambda x: (-x[1], x[0]))[:4]],
            )
            for (real, given), words in ranked[:top]
        ]


def evaluate(tagger: Tagger, sentences: Sequence[Sentence]) -> Report:
    """Tags every sentence from its words alone and compares with its tags."""
    pairs: Counter[tuple[str, str]] = Counter()
    examples: dict[tuple[str, str], Counter[str]] = {}
    counts = {True: [0, 0], False: [0, 0]}
    whole = 0
    for sentence in sentences:
        given = tagger.tag(words_of(sentence)).tags
        wrong = 0
        for position, ((word, real), guess) in enumerate(
            zip(sentence, given, strict=True)
        ):
            right = real == guess
            pairs[real, guess] += 1
            side = counts[tagger.lexicon.known(word, position)]
            side[0] += right
            side[1] += 1
            if not right:
                wrong += 1
                examples.setdefault((real, guess), Counter())[word.lower()] += 1
        whole += wrong == 0
    tags = tuple(sorted({tag for pair in pairs for tag in pair}))
    index = {tag: i for i, tag in enumerate(tags)}
    matrix = np.zeros((len(tags), len(tags)), dtype=int)
    for (real, guess), count in pairs.items():
        matrix[index[real], index[guess]] = count
    return Report(
        tags,
        matrix,
        (counts[True][0], counts[True][1]),
        (counts[False][0], counts[False][1]),
        (whole, len(sentences)),
        examples,
    )


def contenders(settings: Settings) -> list[tuple[str, Callable]]:
    """The taggers of the comparison, from the baseline to the full models, each a function of the sentences."""

    def model(**changes: object) -> Callable:
        return lambda sentences: HmmTagger(sentences, replace(settings, **changes))

    return [
        ("most frequent tag", MostFrequentTag),
        (
            "bigram, rare words only",
            model(order=2, use_suffix=False, use_shape=False),
        ),
        ("bigram, with the shape", model(order=2, use_suffix=False)),
        ("bigram, with the suffix", model(order=2, use_shape=False)),
        ("bigram, with both", model(order=2)),
        ("trigram, with both", model(order=3)),
    ]


GRID: dict[str, tuple[float, ...]] = {
    "word_strength": (0.1, 0.3, 1),
    "suffix_strength": (1, 5, 20),
    "longest": (3, 5, 8),
    "rare": (3, 10, 20),
    "bigram_strength": (1, 10, 100),
    "trigram_strength": (3, 10, 30, 100),
}


def tune(
    train: Sequence[Sentence], dev: Sequence[Sentence], settings: Settings
) -> Iterator[tuple[str, float, float, bool]]:
    """One pass over the grid: tries the values of each setting with the others fixed and keeps the best one.

    Yields each setting, value and accuracy on the development part, and whether it became the choice.
    """
    best = evaluate(HmmTagger(train, settings), dev).accuracy
    yield "start", 0.0, best, True
    for name, values in GRID.items():
        if name == "trigram_strength" and settings.order == 2:
            continue
        for value in values:
            if value == getattr(settings, name):
                continue
            candidate = replace(settings, **{name: value})
            accuracy = evaluate(HmmTagger(train, candidate), dev).accuracy
            chosen = accuracy > best
            if chosen:
                best, settings = accuracy, candidate
            yield name, value, accuracy, chosen
