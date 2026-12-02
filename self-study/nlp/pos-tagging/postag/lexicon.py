"""The probability of each tag given a word: from its counts when it was seen, from its form when it was not."""

from collections import Counter, defaultdict
from collections.abc import Sequence

import numpy as np

from postag.corpus import Sentence
from postag.smoothing import with_prior

SHAPES = ("digit", "capital", "first", "lower")


def shape(word: str, position: int) -> str:
    """digit for 34 or 1.000; capital for Marreca inside a sentence; first for a capital that starts one."""
    if any(char.isdigit() for char in word):
        return "digit"
    if word[:1].isupper():
        return "first" if position == 0 else "capital"
    return "lower"


class Lexicon:
    """P(tag | word). The prior of a word is the estimate from its shape and its suffixes.

    Suffix counts come from the rare words of the training text, which behave like the words to come. Each
    suffix has the one a letter shorter as its prior, down to the shape and then to all the rare words.
    """

    def __init__(
        self,
        sentences: Sequence[Sentence],
        tags: Sequence[str],
        rare: int = 10,
        longest: int = 8,
        word_strength: float = 0.3,
        suffix_strength: float = 10.0,
        use_suffix: bool = True,
        use_shape: bool = True,
    ) -> None:
        self.rare, self.longest = rare, longest
        self.word_strength, self.suffix_strength = word_strength, suffix_strength
        self.use_suffix, self.use_shape = use_suffix, use_shape
        self.tags = tuple(tags)
        index = {tag: i for i, tag in enumerate(self.tags)}
        size = len(self.tags)

        # A capital at the start of a sentence says little: "O" there is the same word as "o".
        self.inside: Counter[str] = Counter(
            word for sentence in sentences for word, _ in sentence[1:]
        )
        self.counts: dict[str, np.ndarray] = defaultdict(lambda: np.zeros(size))
        for sentence in sentences:
            for position, (word, tag) in enumerate(sentence):
                self.counts[self.entry(word, position)][index[tag]] += 1
        self.counts = dict(self.counts)

        self.total = np.zeros(size)
        self.shapes = {name: np.zeros(size) for name in SHAPES}
        self.suffixes: dict[tuple[str, str], np.ndarray] = defaultdict(
            lambda: np.zeros(size)
        )
        for sentence in sentences:
            for position, (word, tag) in enumerate(sentence):
                if self.counts[self.entry(word, position)].sum() > rare:
                    continue
                form, column = self.form(word, position), index[tag]
                self.total[column] += 1
                self.shapes[form][column] += 1
                for length in range(1, longest + 1):
                    if length <= len(word):
                        self.suffixes[form, word[-length:].lower()][column] += 1
        self.suffixes = dict(self.suffixes)
        if self.total.sum() == 0:  # every word is frequent
            self.total = sum(self.counts.values())
        self._guesses: dict[tuple[str, str], np.ndarray] = {}

    def entry(self, word: str, position: int) -> str:
        """The form under which a word is counted: at the start of a sentence, in lower case when that form is
        at least as frequent inside sentences."""
        lower = word.lower()
        if position == 0 and self.inside[lower] >= max(1, self.inside[word]):
            return lower
        return word

    def form(self, word: str, position: int) -> str:
        return shape(word, position) if self.use_shape else "lower"

    def known(self, word: str, position: int) -> bool:
        return self.entry(word, position) in self.counts

    def guess(self, word: str, position: int) -> np.ndarray:
        """P(tag | form of the word), for a word never seen."""
        form = self.form(word, position)
        ending = word[-self.longest :].lower() if self.longest else ""
        if (form, ending) not in self._guesses:
            estimate = self.total / self.total.sum()
            if self.use_shape:
                estimate = with_prior(self.shapes[form], estimate, self.suffix_strength)
            if self.use_suffix:
                for length in range(1, len(ending) + 1):
                    seen = self.suffixes.get((form, ending[-length:]))
                    if seen is None:
                        break
                    estimate = with_prior(seen, estimate, self.suffix_strength)
            self._guesses[form, ending] = estimate
        return self._guesses[form, ending]

    def probabilities(self, word: str, position: int) -> np.ndarray:
        """P(tag | word)."""
        guess = self.guess(word, position)
        seen = self.counts.get(self.entry(word, position))
        return guess if seen is None else with_prior(seen, guess, self.word_strength)
