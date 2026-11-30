"""The split of a corpus, perplexity, the choice of k and d on the validation part, and the comparison table.

Perplexity is the inverse of the probability of the text, normalised by its number of tokens N (every
word and one </s> per sentence; the start markers are given, not predicted):

    PP = exp(-(1/N) sum_i ln P(w_i | h_i))
"""

import math
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from ngram.counts import EOS, NgramCounts, Vocabulary
from ngram.models import MLE, AddK, KneserNey, LanguageModel, Laplace

Sentences = Sequence[Sequence[str]]

K_GRID = (1.0, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01, 0.005, 0.002, 0.001)
D_GRID = (0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95)


@dataclass
class Split:
    train: list[Sequence[str]]
    validation: list[Sequence[str]]
    test: list[Sequence[str]]


def split(
    sentences: Sentences, seed: int = 73, parts: tuple[float, float] = (0.8, 0.1)
) -> Split:
    """Shuffle the sentences with a seed and cut them into training, validation and held-out test parts."""
    order = list(range(len(sentences)))
    random.Random(seed).shuffle(order)
    train_end = round(parts[0] * len(order))
    validation_end = train_end + round(parts[1] * len(order))
    pick = [sentences[i] for i in order]
    return Split(
        pick[:train_end], pick[train_end:validation_end], pick[validation_end:]
    )


def log_prob(model: LanguageModel, sentence: Sequence[str]) -> float:
    """ln P(sentence) under the model: the sum of ln P(w | h) over its words and the final </s>."""
    total = 0.0
    history: list[str] = []
    for word in [*sentence, EOS]:
        p = model.prob(word, history)
        if p <= 0.0:
            return -math.inf
        total += math.log(p)
        history.append(word)
    return total


def token_count(sentences: Sentences) -> int:
    return sum(len(sentence) + 1 for sentence in sentences)


def perplexity(model: LanguageModel, sentences: Sentences) -> float:
    """exp of the mean negative log-probability per token; infinite when some token has probability 0."""
    total = 0.0
    for sentence in sentences:
        total += log_prob(model, sentence)
        if total == -math.inf:
            return math.inf
    return math.exp(-total / token_count(sentences))


@dataclass
class Row:
    order: int
    method: str
    parameter: str
    validation: float
    test: float


def tune(
    make: Callable[[float], LanguageModel], grid: Sequence[float], validation: Sentences
) -> tuple[float, LanguageModel, float]:
    """The value of the grid whose model has the lowest perplexity on the validation part."""
    best: tuple[float, LanguageModel, float] | None = None
    for value in grid:
        model = make(value)
        score = perplexity(model, validation)
        if best is None or score < best[2]:
            best = (value, model, score)
    assert best is not None
    return best


def compare(
    data: Split, orders: Sequence[int] = (1, 2, 3), min_count: int = 2
) -> tuple[Vocabulary, list[Row]]:
    """Perplexity on the validation and test parts for each order and method; k and d chosen on validation."""
    vocab = Vocabulary.from_sentences(data.train, min_count)
    rows: list[Row] = []
    for order in orders:
        counts = NgramCounts(data.train, order, vocab)
        for model in (MLE(counts), Laplace(counts)):
            rows.append(
                Row(
                    order,
                    model.name,
                    "k = 1" if isinstance(model, Laplace) else "",
                    perplexity(model, data.validation),
                    perplexity(model, data.test),
                )
            )
        k, model, score = tune(
            lambda k, counts=counts: AddK(counts, k), K_GRID, data.validation
        )
        rows.append(
            Row(order, "add-k", f"k = {k:g}", score, perplexity(model, data.test))
        )
        for backoff in (False, True):
            grid = [d for d in D_GRID if not backoff or d < 1]
            d, model, score = tune(
                lambda d, counts=counts, backoff=backoff: KneserNey(
                    counts, d, backoff=backoff
                ),
                grid,
                data.validation,
            )
            rows.append(
                Row(
                    order, model.name, f"d = {d:g}", score, perplexity(model, data.test)
                )
            )
    return vocab, rows
