"""The vocabulary and the n-gram counts of a training text, with sentence boundary markers.

A model of order n reads each sentence padded with n - 1 start markers <s> and one end marker </s>:

    order 3:  <s> <s> o pato nada </s>

The words a model predicts, its targets, are the vocabulary: every word seen at least min_count times,
the end marker </s> and, in an open vocabulary, the unknown word <unk>, which stands for every other word.
The start marker is never predicted, so it is not a target.
"""

from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

BOS = "<s>"
EOS = "</s>"
UNK = "<unk>"

Ngram = tuple[str, ...]


class Vocabulary:
    """The targets of the models, in a fixed order, and the mapping of unknown words to <unk>."""

    def __init__(self, words: Iterable[str], open_vocabulary: bool = True) -> None:
        targets = sorted(set(words) - {BOS, EOS, UNK})
        self.open = open_vocabulary
        self.targets: list[str] = [*targets, EOS] + ([UNK] if open_vocabulary else [])
        self.index: dict[str, int] = {word: i for i, word in enumerate(self.targets)}

    @classmethod
    def from_sentences(
        cls,
        sentences: Iterable[Sequence[str]],
        min_count: int = 1,
        open_vocabulary: bool = True,
    ) -> "Vocabulary":
        """Every word seen at least min_count times; the others will be read as <unk>.

        A closed vocabulary has no <unk>: every word must be known, as in the examples computed by hand.
        """
        frequency = Counter(word for sentence in sentences for word in sentence)
        return cls(
            (word for word, count in frequency.items() if count >= min_count),
            open_vocabulary,
        )

    def __len__(self) -> int:
        return len(self.targets)

    def __contains__(self, word: object) -> bool:
        return word in self.index

    def map(self, sentence: Sequence[str]) -> list[str]:
        """The sentence with every word outside the vocabulary replaced by <unk>."""
        if not self.open:
            unknown = [word for word in sentence if word not in self.index]
            if unknown:
                raise ValueError(f"{unknown[0]!r} is not in the closed vocabulary")
            return list(sentence)
        return [word if word in self.index else UNK for word in sentence]


def pad(sentence: Sequence[str], order: int) -> list[str]:
    """The sentence with order - 1 start markers and one end marker."""
    return [BOS] * (order - 1) + list(sentence) + [EOS]


def windows(sentence: Sequence[str], order: int, size: int) -> Iterable[Ngram]:
    """The n-grams of the given size (at most order) of the padded sentence that end in a target."""
    padded = pad(sentence, order)
    for end in range(order - 1, len(padded)):
        yield tuple(padded[end + 1 - size : end + 1])


@dataclass
class Table:
    """For each context, the words that follow it and their counts, with the sum and the number of types."""

    followers: dict[Ngram, dict[str, int]] = field(default_factory=dict)
    totals: dict[Ngram, int] = field(default_factory=dict)
    types: dict[Ngram, int] = field(default_factory=dict)

    def add(self, context: Ngram, word: str, count: int) -> None:
        row = self.followers.setdefault(context, {})
        if word not in row:
            self.types[context] = self.types.get(context, 0) + 1
        row[word] = row.get(word, 0) + count
        self.totals[context] = self.totals.get(context, 0) + count

    def count(self, context: Ngram, word: str) -> int:
        return self.followers.get(context, {}).get(word, 0)


class NgramCounts:
    """The counts of every size from 1 to order, read from sentences already mapped to the vocabulary.

    - ngrams[k]: how many times each k-gram occurs (only k-grams that end in a target);
    - raw(k): the k-gram counts as a table from the context of k - 1 words to the next word;
    - continuation(k), for k < order: for each k-gram, the number of different words seen right before
      it, N1+(. h w), as a table. Kneser-Ney uses these counts at every order below the highest.
    """

    def __init__(
        self, sentences: Iterable[Sequence[str]], order: int, vocab: Vocabulary
    ) -> None:
        if order < 1:
            raise ValueError("the order of a model is at least 1")
        self.order = order
        self.vocab = vocab
        self.ngrams: dict[int, Counter[Ngram]] = {
            k: Counter() for k in range(1, order + 1)
        }
        self.sentences = 0
        self.tokens = 0
        for sentence in sentences:
            mapped = vocab.map(sentence)
            self.sentences += 1
            self.tokens += len(mapped) + 1
            for k in range(1, order + 1):
                self.ngrams[k].update(windows(mapped, order, k))
        self._raw: dict[int, Table] = {}
        self._continuation: dict[int, Table] = {}

    def raw(self, k: int) -> Table:
        if k not in self._raw:
            table = Table()
            for gram, count in self.ngrams[k].items():
                table.add(gram[:-1], gram[-1], count)
            self._raw[k] = table
        return self._raw[k]

    def continuation(self, k: int) -> Table:
        if not 1 <= k < self.order:
            raise ValueError(
                "continuation counts exist for the orders below the highest"
            )
        if k not in self._continuation:
            table = Table()
            for gram in self.ngrams[k + 1]:
                table.add(gram[1:-1], gram[-1], 1)
            self._continuation[k] = table
        return self._continuation[k]
