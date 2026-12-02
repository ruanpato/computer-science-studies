"""The attack: a first key from the frequencies of the letters, and hill climbing from it and from random keys.

A candidate is an array p with the plain letter p[x] that each cipher letter x stands for. Its score is the
logarithm of the probability that the model gives to the decrypted text. Only the counts of the pairs of the
ciphertext matter, so the text is read once:

    score(p) = sum over the pairs xy of count[x, y] * log2 P(p[y] | p[x])

A step exchanges the meanings of two cipher letters. Each climb takes the best of the 325 exchanges while it
improves the score, and stops at a key that no exchange improves. The best of these keys then climb again on the
triples of letters, which say more and cost more.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import NamedTuple

import numpy as np

from breaker.letters import GAP, SEPARATOR, count_ngrams, to_numbers
from breaker.model import Model
from coding.substitution import LATIN, Key

LETTERS = 26
FIRST, SECOND = np.triu_indices(LETTERS, 1)  # the 325 exchanges
EPSILON = 1e-7  # a smaller gain is only the rounding of the sums

Candidate = np.ndarray
Gains = Callable[[Candidate], np.ndarray]  # what each of the 325 exchanges adds


class NothingToAttack(ValueError):
    """The ciphertext has too few letters to count a single pair."""


@dataclass(frozen=True, slots=True)
class Step:
    score: float  # log2 P per unit
    unit: str  # "pair" or "triple"
    key: Key
    exchanged: str = ""  # the two cipher letters of the exchange that led here


@dataclass(frozen=True, slots=True)
class Result:
    key: Key
    score: float  # log2 P per unit
    unit: str  # "triple" when the triples were used, and "pair" when not
    first: Key  # the key of the letter frequencies alone
    climb: list[Step] = field(repr=False)  # the way to the best key
    pair_scores: list[float] = field(repr=False)  # where each climb ended, per pair
    unseen: str  # cipher letters that never appear: their places in the key are a guess


def key_of(p: Candidate) -> Key:
    """The key of the cipher whose decryption is p."""
    letters = [""] * LETTERS
    for cipher, plain in enumerate(p[:LETTERS]):
        letters[plain] = LATIN[cipher]
    return Key("".join(letters))


def candidate_of(key: Key, symbols: int = LETTERS) -> Candidate:
    """The decryption of a key as an array; the separator of words, when there is one, stands for itself."""
    plain = [LATIN.index(letter) for letter in key.decrypt(LATIN)]
    return np.array(plain + list(range(LETTERS, symbols)))


def frequency_candidate(numbers: np.ndarray, model: Model) -> Candidate:
    """The most frequent cipher letter is taken for the most frequent letter of the language, and so on."""
    seen = numbers[(numbers != GAP) & (numbers != SEPARATOR)]
    by_frequency = np.argsort(-np.bincount(seen, minlength=LETTERS), kind="stable")
    p = np.arange(model.symbols)
    p[by_frequency] = model.by_frequency()
    return p


def random_candidate(source: np.random.Generator, symbols: int) -> Candidate:
    p = np.arange(symbols)
    p[:LETTERS] = source.permutation(LETTERS)
    return p


def pair_score(counts: np.ndarray, table: np.ndarray, p: Candidate) -> float:
    return float((counts * table[np.ix_(p, p)]).sum())


def pair_gains(counts: np.ndarray, table: np.ndarray, p: Candidate) -> np.ndarray:
    """What each exchange adds to the pair score, without computing the score again.

    With m[x, y] = table[p[x], p[y]], exchanging i and j changes only the rows and the columns i and j. The sums
    over them come from two matrix products, which also count the four cells where i and j meet; those are taken
    out and added as they really change.
    """
    c, m = counts, table[np.ix_(p, p)]
    sums = c @ m.T + c.T @ m
    own = np.diag(sums)
    everywhere = sums + sums.T - own[:, None] - own[None, :]
    c_ii, c_jj = np.diag(c)[:, None], np.diag(c)[None, :]
    m_ii, m_jj = np.diag(m)[:, None], np.diag(m)[None, :]
    c_ij, c_ji, m_ij, m_ji = c, c.T, m, m.T
    counted = (
        (c_ii - c_ji) * (m_ji - m_ii)
        + (c_ij - c_jj) * (m_jj - m_ij)
        + (c_ii - c_ij) * (m_ij - m_ii)
        + (c_ji - c_jj) * (m_jj - m_ji)
    )
    corners = (c_ii - c_jj) * (m_jj - m_ii) + (c_ij - c_ji) * (m_ji - m_ij)
    return (everywhere - counted + corners)[FIRST, SECOND]


@dataclass(frozen=True, slots=True)
class Triples:
    """The different triples of the ciphertext, and how many times each one appears."""

    x: np.ndarray
    y: np.ndarray
    z: np.ndarray
    count: np.ndarray

    @classmethod
    def of(cls, numbers: np.ndarray, symbols: int) -> "Triples":
        counts = count_ngrams(numbers, 3, symbols)
        x, y, z = np.nonzero(counts)
        return cls(x, y, z, counts[x, y, z])

    def score(self, table: np.ndarray, p: Candidate) -> float:
        return float(table[p[self.x], p[self.y], p[self.z]] @ self.count)

    def gains(self, table: np.ndarray, p: Candidate) -> np.ndarray:
        exchanged = np.tile(p, (len(FIRST), 1))
        row = np.arange(len(FIRST))
        exchanged[row, FIRST], exchanged[row, SECOND] = p[SECOND], p[FIRST]
        scores = (
            table[exchanged[:, self.x], exchanged[:, self.y], exchanged[:, self.z]]
            @ self.count
        )
        return scores - self.score(table, p)


class Move(NamedTuple):
    p: Candidate
    exchanged: str
    gain: float


Path = list[Move]


def climb(p: Candidate, gains: Gains) -> Path:
    """The best exchange again and again, until none improves."""
    path = [Move(p, "", 0.0)]
    while True:
        gain = gains(p)
        best = int(np.argmax(gain))
        if gain[best] <= EPSILON:
            return path
        i, j = int(FIRST[best]), int(SECOND[best])
        p = p.copy()
        p[[i, j]] = p[[j, i]]
        path.append(Move(p, LATIN[i] + LATIN[j], float(gain[best])))


def with_scores(path: Path, end: float, count: int, unit: str) -> list[Step]:
    """The steps of a climb with their scores, which follow from the last one and the gains."""
    steps = []
    for move in reversed(path):
        steps.append(Step(end / count, unit, key_of(move.p), move.exchanged))
        end -= move.gain
    return steps[::-1]


def attack(
    ciphertext: str,
    model: Model,
    *,
    restarts: int = 30,
    seed: int = 92,
    triples: bool = True,
    finalists: int = 5,
) -> Result:
    """The most likely key of a ciphertext, for a model of the language it was written in.

    The first climb starts from the letter frequencies, and the others from keys drawn with the seed.
    """
    numbers = to_numbers(ciphertext, model.spaces)
    counts = count_ngrams(numbers, 2, model.symbols)
    pairs = int(counts.sum())
    present = np.unique(numbers[(numbers != GAP) & (numbers != SEPARATOR)])
    if not len(present) or not pairs:
        raise NothingToAttack("the ciphertext needs at least two letters")

    def pair_climb(p: Candidate) -> Path:
        return climb(p, lambda q: pair_gains(counts, model.pairs, q))

    source = np.random.default_rng(seed)
    first = frequency_candidate(numbers, model)
    starts = [first] + [
        random_candidate(source, model.symbols) for _ in range(restarts)
    ]
    climbs = [pair_climb(p) for p in starts]
    ends = [pair_score(counts, model.pairs, path[-1].p) for path in climbs]
    ranking = sorted(range(len(climbs)), key=lambda i: -ends[i])
    chosen, unit, score = ranking[0], "pair", ends[ranking[0]] / pairs
    way = with_scores(climbs[chosen], ends[chosen], pairs, "pair")

    table = Triples.of(numbers, model.symbols)
    total = int(table.count.sum())
    if triples and total:
        different: dict[
            bytes, int
        ] = {}  # the ends of the climbs, each once, from the best one
        for i in ranking:
            different.setdefault(climbs[i][-1].p.tobytes(), i)
        best = None
        for i in list(different.values())[:finalists]:
            path = climb(climbs[i][-1].p, lambda q: table.gains(model.triples, q))
            end = table.score(model.triples, path[-1].p)
            if best is None or end > best[0]:
                best = end, i, path
        end, chosen, path = best
        unit, score = "triple", end / total
        way = with_scores(climbs[chosen], ends[chosen], pairs, "pair")
        way += with_scores(path, end, total, "triple")
    return Result(
        key=way[-1].key,
        score=score,
        unit=unit,
        first=key_of(first),
        climb=way,
        pair_scores=[end / pairs for end in ends],
        unseen="".join(c for i, c in enumerate(LATIN) if i not in present),
    )
