"""The frequencies of the language: letters, pairs of letters and triples, counted in a corpus.

These are n-gram models whose units are letters, the simplest case of the models of
self-study/nlp/ngram-models: the probability of a letter given the one or the two before it.
"""

import math
from dataclasses import dataclass

import numpy as np

from breaker.letters import SEPARATOR, count_ngrams, plain_numbers

ADD = 0.5  # added to each count of a pair, so that a pair never seen is unlikely and not impossible
PSEUDO = 4.0  # weight of the pair model inside the triple model


@dataclass(frozen=True, slots=True)
class Model:
    spaces: bool
    letters: np.ndarray  # share of each of the 26 letters
    pair_counts: np.ndarray  # pair_counts[a, b]: how many times b came after a
    pairs: np.ndarray  # pairs[a, b] = log2 P(b | a)
    triples: np.ndarray  # triples[a, b, c] = log2 P(c | a b)
    typical: dict[
        str, float
    ]  # log2 P per "pair" and per "triple" of the text that was counted
    size: int  # letters counted

    @property
    def symbols(self) -> int:
        """27 with the separator of words, 26 without it."""
        return len(self.pairs)

    def by_frequency(self) -> np.ndarray:
        """The letters, from the most to the least frequent."""
        return np.argsort(-self.letters, kind="stable")


def train(text: str, spaces: bool) -> Model:
    """The model of a text in Portuguese."""
    numbers = plain_numbers(text, spaces)
    symbols = SEPARATOR + 1 if spaces else SEPARATOR
    letters = np.bincount(numbers[(numbers >= 0) & (numbers < SEPARATOR)], minlength=26)
    if not letters.sum():
        raise ValueError("the text of the model has no letters")
    pair_counts = count_ngrams(numbers, 2, symbols)
    pairs = (pair_counts + ADD) / (
        pair_counts.sum(axis=1, keepdims=True) + ADD * symbols
    )
    triple_counts = count_ngrams(numbers, 3, symbols)
    triples = (triple_counts + PSEUDO * pairs[None]) / (
        triple_counts.sum(axis=2, keepdims=True) + PSEUDO
    )
    log_pairs, log_triples = np.log2(pairs), np.log2(triples)
    return Model(
        spaces=spaces,
        letters=letters / letters.sum(),
        pair_counts=pair_counts,
        pairs=log_pairs,
        triples=log_triples,
        typical={
            "pair": float((pair_counts * log_pairs).sum() / pair_counts.sum()),
            "triple": float((triple_counts * log_triples).sum() / triple_counts.sum()),
        },
        size=int(letters.sum()),
    )


def unicity_distance(model: Model) -> float:
    """Shannon's estimate of the letters a ciphertext needs to have a single likely solution.

    Each letter brings log2 26 bits and only H of them are a surprise, so it says log2 26 - H bits about the key,
    which has log2 26! bits. H is the one of the pairs of this model, without the spaces.
    """
    key_bits = math.log2(math.factorial(26))
    return key_bits / (math.log2(26) + model.typical["pair"])
