"""N-gram language models: maximum likelihood, add-k (Laplace when k = 1) and Kneser-Ney.

Every model gives P(w | h), the probability of the target w after the context h, the n - 1 tokens before
it, both as one number (prob) and as a vector over all the targets of the vocabulary (distribution).

- MLE: c(h w) / c(h). Zero for every n-gram the training text did not show.
- AddK: (c(h w) + k) / (c(h) + k |V|). Laplace smoothing is k = 1.
- KneserNey, interpolated (Chen and Goodman):
      P(w | h) = max(c(h w) - d, 0) / c(h) + d N1+(h .) / c(h) * P(w | h'),
  where h' is h without its first word. The highest order uses the counts c; every lower order uses the
  continuation counts N1+(. h w), the number of different words seen before h w. The recursion ends in
  the uniform distribution 1 / |V|.
- KneserNey, backoff (the form of Kneser and Ney): the discounted estimate for the n-grams that were seen,
  and the lower order, scaled by alpha(h) so that the whole sums to one, for the others.
"""

from collections.abc import Sequence

import numpy as np

from ngram.counts import BOS, NgramCounts, Table, Vocabulary


class LanguageModel:
    """What every model shares: its order, its vocabulary and how a context is cut and mapped."""

    name = "model"

    def __init__(self, counts: NgramCounts, vocab_size: int | None = None) -> None:
        self.counts = counts
        self.order = counts.order
        self.vocab: Vocabulary = counts.vocab
        # |V| in the formulas. It is the number of targets; the comparison with NLTK passes the size that
        # NLTK counts, which also has <s>.
        self.size = vocab_size if vocab_size is not None else len(self.vocab)

    def context(self, history: Sequence[str]) -> tuple[str, ...]:
        """The last order - 1 tokens of the history, mapped to the vocabulary, with <s> before a short one."""
        if self.order == 1:
            return ()
        mapped = [
            word if word == BOS else self.vocab.map([word])[0] for word in history
        ]
        padded = [BOS] * (self.order - 1) + mapped
        return tuple(padded[len(padded) - (self.order - 1) :])

    def prob(self, word: str, history: Sequence[str] = ()) -> float:
        return self._prob(self.vocab.map([word])[0], self.context(history))

    def distribution(self, history: Sequence[str] = ()) -> np.ndarray:
        """P(w | h) for every target w, in the order of vocab.targets."""
        return self._distribution(self.context(history))

    def _prob(self, word: str, context: tuple[str, ...]) -> float:
        raise NotImplementedError

    def _distribution(self, context: tuple[str, ...]) -> np.ndarray:
        raise NotImplementedError

    def _scatter(
        self, row: dict[str, int], scale: float, shift: float = 0.0
    ) -> np.ndarray:
        vector = np.zeros(len(self.vocab))
        for word, count in row.items():
            vector[self.vocab.index[word]] = (count - shift) * scale
        return vector


class MLE(LanguageModel):
    """Relative frequencies, without smoothing."""

    name = "MLE"

    def _prob(self, word: str, context: tuple[str, ...]) -> float:
        table = self.counts.raw(self.order)
        total = table.totals.get(context, 0)
        return table.count(context, word) / total if total else 0.0

    def _distribution(self, context: tuple[str, ...]) -> np.ndarray:
        table = self.counts.raw(self.order)
        total = table.totals.get(context, 0)
        if not total:
            return np.zeros(len(self.vocab))
        return self._scatter(table.followers[context], 1.0 / total)


class AddK(LanguageModel):
    """Add k to every count of the highest order; k = 1 is Laplace smoothing."""

    def __init__(
        self, counts: NgramCounts, k: float = 1.0, vocab_size: int | None = None
    ) -> None:
        if k <= 0:
            raise ValueError("k must be positive")
        super().__init__(counts, vocab_size)
        self.k = k
        self.name = "Laplace" if k == 1 else f"add-{k:g}"

    def _prob(self, word: str, context: tuple[str, ...]) -> float:
        table = self.counts.raw(self.order)
        total = table.totals.get(context, 0)
        return (table.count(context, word) + self.k) / (total + self.k * self.size)

    def _distribution(self, context: tuple[str, ...]) -> np.ndarray:
        table = self.counts.raw(self.order)
        total = table.totals.get(context, 0)
        denominator = total + self.k * self.size
        vector = np.full(len(self.vocab), self.k / denominator)
        for word, count in table.followers.get(context, {}).items():
            vector[self.vocab.index[word]] += count / denominator
        return vector


class Laplace(AddK):
    name = "Laplace"

    def __init__(self, counts: NgramCounts, vocab_size: int | None = None) -> None:
        super().__init__(counts, 1.0, vocab_size)


class KneserNey(LanguageModel):
    """Kneser-Ney smoothing with one absolute discount d, interpolated or as a backoff.

    lowest = "continuation" discounts the unigram level of continuation counts, N1+(. w) / N1+(. .), like
    the others, and interpolates it with the uniform distribution 1 / |V|. lowest = "plain" ends the
    recursion in N1+(. w) / N1+(. .) itself, without discount and without the uniform distribution, as
    NLTK's KneserNeyInterpolated does: a word never seen after another word then gets probability 0.
    """

    def __init__(
        self,
        counts: NgramCounts,
        discount: float = 0.75,
        backoff: bool = False,
        lowest: str = "continuation",
        vocab_size: int | None = None,
    ) -> None:
        if not 0 < discount <= 1:
            raise ValueError("the discount d must be in (0, 1]")
        if backoff and discount == 1:
            raise ValueError(
                "a backoff model needs d < 1, or the words seen once get nothing"
            )
        if lowest not in ("continuation", "plain"):
            raise ValueError("lowest is 'continuation' or 'plain'")
        super().__init__(counts, vocab_size)
        self.discount = discount
        self.backoff = backoff
        self.lowest = lowest
        self.name = "KN backoff" if backoff else "KN interpolated"
        self._alpha: dict[tuple[int, tuple[str, ...]], float] = {}

    def _table(self, level: int) -> Table:
        if level == self.order:
            return self.counts.raw(level)
        return self.counts.continuation(level)

    def _plain_unigrams(self, level: int) -> bool:
        return level == 1 and self.lowest == "plain" and self.order > 1

    def _row(
        self, level: int, context: tuple[str, ...]
    ) -> tuple[Table, tuple[str, ...], int]:
        table = self._table(level)
        h = context[len(context) - (level - 1) :] if level > 1 else ()
        return table, h, table.totals.get(h, 0)

    # A backoff model keeps the discounted estimate where the n-gram was seen; the lowest level always
    # interpolates, so that the discounted mass has somewhere to go even when every word was seen.
    def _backs_off(self, level: int) -> bool:
        return self.backoff and level > 1

    def _level_prob(self, word: str, context: tuple[str, ...], level: int) -> float:
        if level == 0:
            return 1.0 / self.size
        table, h, total = self._row(level, context)
        if self._plain_unigrams(level):
            return table.count(h, word) / total
        if not total:
            return self._level_prob(word, context, level - 1)
        d = self.discount
        count = table.count(h, word)
        if self._backs_off(level):
            if count:
                return (count - d) / total
            return self._alpha_of(level, context, table, h, total) * self._level_prob(
                word, context, level - 1
            )
        lower = self._level_prob(word, context, level - 1)
        return max(count - d, 0.0) / total + d * table.types[h] / total * lower

    def _alpha_of(
        self,
        level: int,
        context: tuple[str, ...],
        table: Table,
        h: tuple[str, ...],
        total: int,
    ) -> float:
        key = (level, h)
        if key not in self._alpha:
            seen_lower = sum(
                self._level_prob(word, context, level - 1)
                for word in table.followers[h]
            )
            left = self.discount * table.types[h] / total
            self._alpha[key] = left / (1.0 - seen_lower) if seen_lower < 1.0 else 0.0
        return self._alpha[key]

    def _level_distribution(self, context: tuple[str, ...], level: int) -> np.ndarray:
        if level == 0:
            return np.full(len(self.vocab), 1.0 / self.size)
        table, h, total = self._row(level, context)
        if self._plain_unigrams(level):
            return self._scatter(table.followers[h], 1.0 / total)
        lower = self._level_distribution(context, level - 1)
        if not total:
            return lower
        d = self.discount
        row = table.followers[h]
        if self._backs_off(level):
            vector = self._alpha_of(level, context, table, h, total) * lower
            for word, count in row.items():
                vector[self.vocab.index[word]] = (count - d) / total
            return vector
        vector = d * table.types[h] / total * lower
        for word, count in row.items():
            vector[self.vocab.index[word]] += max(count - d, 0.0) / total
        return vector

    def _prob(self, word: str, context: tuple[str, ...]) -> float:
        return self._level_prob(word, context, self.order)

    def _distribution(self, context: tuple[str, ...]) -> np.ndarray:
        return self._level_distribution(context, self.order)


def build(
    method: str, counts: NgramCounts, parameter: float | None = None
) -> LanguageModel:
    """A model by name: mle, laplace, add-k (parameter k), kn or kn-backoff (parameter d)."""
    if method == "mle":
        return MLE(counts)
    if method == "laplace":
        return Laplace(counts)
    if method == "add-k":
        return AddK(counts, 0.01 if parameter is None else parameter)
    if method in ("kn", "kn-backoff"):
        d = 0.75 if parameter is None else parameter
        return KneserNey(counts, d, backoff=method == "kn-backoff")
    raise ValueError(f"unknown method {method!r}")


METHODS = ("mle", "laplace", "add-k", "kn", "kn-backoff")
