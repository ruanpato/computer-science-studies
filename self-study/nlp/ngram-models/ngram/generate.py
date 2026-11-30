"""Text from a model: sentences sampled word by word with a seed, and the most likely next words."""

from collections.abc import Sequence

import numpy as np

from ngram.counts import EOS, UNK
from ngram.models import LanguageModel


def next_word_distribution(model: LanguageModel, history: Sequence[str]) -> np.ndarray:
    """P(w | h) over the targets without <unk>, scaled again to sum to one.

    <unk> stays only when it is the one word a model has seen after the context, as an unsmoothed model
    can have.
    """
    vector = model.distribution(history).copy()
    if UNK in model.vocab:
        unknown = model.vocab.index[UNK]
        if vector.sum() - vector[unknown] > 0.0:
            vector[unknown] = 0.0
    total = vector.sum()
    if total <= 0.0:
        raise ValueError(
            "the model gives no probability to any word after this context"
        )
    return vector / total


def sample_sentence(
    model: LanguageModel, rng: np.random.Generator, max_words: int = 40
) -> list[str]:
    """One sentence: draw w from P(w | h), append it to h, and stop at </s> or after max_words words."""
    words: list[str] = []
    while len(words) < max_words:
        p = next_word_distribution(model, words)
        word = model.vocab.targets[rng.choice(len(p), p=p)]
        if word == EOS:
            break
        words.append(word)
    return words


def generate(
    model: LanguageModel, seed: int, count: int = 3, max_words: int = 40
) -> list[list[str]]:
    """count sentences drawn with numpy.random.default_rng(seed); the same seed gives the same text."""
    rng = np.random.default_rng(seed)
    return [sample_sentence(model, rng, max_words) for _ in range(count)]


def suggest(
    model: LanguageModel, history: Sequence[str], top: int = 5
) -> list[tuple[str, float]]:
    """The top most likely next words after the history (</s> means the sentence may end), without <unk>."""
    p = model.distribution(history)
    if UNK in model.vocab:
        p[model.vocab.index[UNK]] = -1.0
    best = np.argsort(-p, kind="stable")[:top]
    return [(model.vocab.targets[i], float(p[i])) for i in best if p[i] > 0.0]


def detokenize(words: Sequence[str]) -> str:
    """Join tokens with spaces, without a space before punctuation that closes, and capitalise the first."""
    text = ""
    for word in words:
        if (
            text
            and word not in {".", ",", ";", ":", "!", "?", ")", "»", "…"}
            and not text.endswith(("(", "«"))
        ):
            text += " "
        text += word
    return text[:1].upper() + text[1:]
