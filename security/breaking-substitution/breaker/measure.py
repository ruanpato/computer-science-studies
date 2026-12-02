"""How often the attack works: passages never counted, enciphered with random keys, attacked and compared."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass

import numpy as np

from breaker.attack import attack
from breaker.letters import letter_count
from breaker.model import Model
from coding.substitution import LATIN, Key, prepare

READ = 0.95  # with this share of the letters right, a person reads the text and mends the rest


def letters_right(found: str, plain: str) -> float:
    """The share of the letters of the plaintext that the attack got right."""
    pairs = [
        (a, b) for a, b in zip(found.lower(), plain.lower(), strict=True) if b in LATIN
    ]
    return sum(a == b for a, b in pairs) / len(pairs)


def passage(words: list[str], letters: int, source: np.random.Generator) -> str:
    """Consecutive words from a random place, until they have this number of letters; the last one may be cut."""
    start = int(source.integers(len(words)))
    chosen, missing = [], letters
    while missing > 0:
        word = words[start % len(words)][:missing]
        chosen.append(word)
        missing -= len(word)
        start += 1
    return " ".join(chosen)


def plain_words(text: str) -> list[str]:
    """The words of a text in small letters, without accents and signs."""
    plain = prepare(text, accents="strip").lower()
    return "".join(c if c in LATIN else " " for c in plain).split()


@dataclass(frozen=True, slots=True)
class Row:
    letters: int
    first: float  # mean share of letters right with the frequencies alone
    pairs: float  # the same after climbing on the pairs
    pairs_read: float  # share of the passages with at least READ of the letters right
    triples: float
    triples_read: float


def measure(
    model: Model,
    held_out: str,
    lengths: Iterable[int],
    *,
    trials: int = 50,
    restarts: int = 30,
    seed: int = 92,
) -> Iterator[Row]:
    """One row per length. Each trial has its own passage, key and seed, the same for every way of attacking."""
    words = plain_words(held_out)
    for length in lengths:
        shares = np.zeros((trials, 3))
        for trial in range(trials):
            source = np.random.default_rng([seed, length, trial])
            plain = passage(words, length, source)
            if not model.spaces:
                plain = plain.replace(" ", "")
            assert letter_count(plain) == length
            key = Key.generate(int(source.integers(2**32)))
            cipher = key.encrypt(plain)
            by_pairs, by_triples = (
                attack(cipher, model, restarts=restarts, seed=trial, triples=triples)
                for triples in (False, True)
            )
            for column, found in enumerate(
                (by_pairs.first, by_pairs.key, by_triples.key)
            ):
                shares[trial, column] = letters_right(found.decrypt(cipher), plain)
        mean, read = shares.mean(axis=0), (shares >= READ).mean(axis=0)
        yield Row(length, *map(float, (mean[0], mean[1], read[1], mean[2], read[2])))
