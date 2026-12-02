"""The vocabulary: counts, the subsampling of frequent words and the table that negative words are drawn from."""

from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

import numpy as np

NOISE_POWER = 0.75


@dataclass(frozen=True)
class Vocabulary:
    """The words from the most to the least frequent (ties in alphabetical order), with their counts. The number of a
    word is its place in the list, and its row in every matrix of vectors."""

    words: tuple[str, ...]
    counts: np.ndarray
    index: dict[str, int] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "index", {w: i for i, w in enumerate(self.words)})

    def __len__(self) -> int:
        return len(self.words)

    @classmethod
    def build(cls, sentences: Iterable[Sequence[str]], min_count: int) -> "Vocabulary":
        """The words seen at least `min_count` times."""
        counts = Counter(word for sentence in sentences for word in sentence)
        kept = sorted(
            (item for item in counts.items() if item[1] >= min_count),
            key=lambda item: (-item[1], item[0]),
        )
        if len(kept) < 2:
            raise ValueError(
                f"fewer than two words appear {min_count} times; use a larger text or a smaller minimum"
            )
        return cls(
            tuple(word for word, _ in kept),
            np.array([count for _, count in kept], dtype=np.int64),
        )

    def keep_probabilities(self, threshold: float) -> np.ndarray:
        """The chance that each occurrence of a word stays in the text of an epoch: sqrt(t / f), at most 1, where f is
        the share of the word in the text. A threshold of 0 keeps everything."""
        if threshold <= 0:
            return np.ones(len(self))
        return np.minimum(1.0, np.sqrt(threshold * self.counts.sum() / self.counts))

    def noise_distribution(self, power: float = NOISE_POWER) -> np.ndarray:
        """The distribution of the negative words: the counts raised to 3/4, normalised."""
        weights = self.counts.astype(float) ** power
        return weights / weights.sum()


class NoiseTable:
    """Draws from a distribution over n words in constant time, with the alias method of Walker.

    The table has n slots of probability 1/n. Slot i belongs to word i up to the share `cut[i]`, and the rest of it to
    one other word, `alias[i]`. A draw picks a slot and then one of its two words, so that a table as large as the
    vocabulary is exact, and not an approximation by repeated entries.
    """

    def __init__(self, distribution: np.ndarray) -> None:
        n = len(distribution)
        scaled = np.asarray(distribution, dtype=float) * n
        self.cut = np.ones(n)
        self.alias = np.arange(n)
        small = [i for i in range(n) if scaled[i] < 1]
        large = [i for i in range(n) if scaled[i] >= 1]
        while small and large:
            low, high = small.pop(), large[-1]
            self.cut[low], self.alias[low] = scaled[low], high
            scaled[high] -= 1 - scaled[low]
            if scaled[high] < 1:
                small.append(large.pop())

    def draw(self, rng: np.random.Generator, shape: tuple[int, ...]) -> np.ndarray:
        slot = rng.integers(len(self.cut), size=shape)
        return np.where(rng.random(shape) < self.cut[slot], slot, self.alias[slot])

    def probabilities(self) -> np.ndarray:
        """The distribution that the table draws from, added up slot by slot."""
        n = len(self.cut)
        rest = np.bincount(self.alias, weights=1 - self.cut, minlength=n)
        return (self.cut + rest) / n


@dataclass(frozen=True)
class Encoded:
    """A text as numbers: the words of the vocabulary one after the other, and the number of the sentence of each.
    Words that are not in the vocabulary are dropped, so that their neighbours become neighbours of each other."""

    ids: np.ndarray
    sentence: np.ndarray

    def __len__(self) -> int:
        return len(self.ids)


def encode(sentences: Iterable[Sequence[str]], vocabulary: Vocabulary) -> Encoded:
    ids: list[int] = []
    lengths: list[int] = []
    index = vocabulary.index
    for sentence in sentences:
        before = len(ids)
        ids.extend(index[word] for word in sentence if word in index)
        lengths.append(len(ids) - before)
    return Encoded(
        np.array(ids, dtype=np.int32),
        np.repeat(np.arange(len(lengths), dtype=np.int32), lengths),
    )
