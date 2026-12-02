"""The taggers: the most frequent tag of each word, and hidden Markov models of one or two tags of context.

The states are the tags and the symbols are the words. Viterbi and the posteriors come from the work
self-study/bayesian-and-stochastic/hidden-markov-models, which takes the score of each word under each tag
from outside; that is how words never seen get one.
"""

import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

import numpy as np

from postag.corpus import Sentence
from postag.lexicon import Lexicon
from postag.smoothing import with_prior

HMM_WORK = (
    Path(__file__).resolve().parents[3]
    / "bayesian-and-stochastic"
    / "hidden-markov-models"
)
if str(HMM_WORK) not in sys.path:
    sys.path.insert(0, str(HMM_WORK))

import hmm
from hmm.model import safe_log


@dataclass(frozen=True)
class Settings:
    """The choices of a tagger. The defaults were chosen on the development part of the corpus."""

    order: int = 3  # 2: one tag of context; 3: two tags
    rare: int = 10  # words seen at most this many times teach the suffixes
    longest: int = 8  # the longest suffix
    word_strength: float = 0.3
    suffix_strength: float = 10.0
    bigram_strength: float = 100.0
    trigram_strength: float = 10.0
    use_suffix: bool = True
    use_shape: bool = True


class Tagged(NamedTuple):
    tags: list[str]
    confidence: np.ndarray | None  # P(tag at this position | sentence), when asked for


class MostFrequentTag:
    """The baseline: each known word gets its most frequent tag, and an unknown word the most frequent tag of
    the training text."""

    name = "most frequent tag"

    def __init__(self, sentences: Sequence[Sentence]) -> None:
        self.tags = tag_set(sentences)
        self.lexicon = Lexicon(sentences, self.tags, longest=0)
        self.usual = self.tags[int(np.argmax(sum(self.lexicon.counts.values())))]

    def tag(self, words: Sequence[str]) -> Tagged:
        chosen = []
        for position, word in enumerate(words):
            counts = self.lexicon.counts.get(self.lexicon.entry(word, position))
            chosen.append(
                self.usual if counts is None else self.tags[int(counts.argmax())]
            )
        return Tagged(chosen, None)


def tag_set(sentences: Sequence[Sentence]) -> tuple[str, ...]:
    return tuple(sorted({tag for sentence in sentences for _, tag in sentence}))


class HmmTagger:
    """P(words, tags) = product of P(tag | previous tags) P(word | tag), with an end of sentence.

    P(word | tag) = P(tag | word) P(word) / P(tag) by Bayes' rule. P(word) is the same for every tag, so it is
    left aside and the scores are P(tag | word) / P(tag).
    """

    def __init__(
        self, sentences: Sequence[Sentence], settings: Settings | None = None
    ) -> None:
        if not sentences:
            raise ValueError("there is no sentence to learn from")
        self.settings = settings = settings or Settings()
        if settings.order not in (2, 3):
            raise ValueError(f"the order must be 2 or 3, not {settings.order}")
        self.tags = tag_set(sentences)
        self.lexicon = Lexicon(
            sentences,
            self.tags,
            settings.rare,
            settings.longest,
            settings.word_strength,
            settings.suffix_strength,
            settings.use_suffix,
            settings.use_shape,
        )
        self._count_tags(sentences)
        self._make_states()

    @property
    def name(self) -> str:
        return {2: "bigram HMM", 3: "trigram HMM"}[self.settings.order]

    def _count_tags(self, sentences: Sequence[Sentence]) -> None:
        """The transitions, smoothed. Index K is the start in a context and the end in an outcome."""
        size = len(self.tags)
        index = {tag: i for i, tag in enumerate(self.tags)}
        pairs = np.zeros((size + 1, size + 1))
        triples = np.zeros((size + 1, size + 1, size + 1))
        for sentence in sentences:
            path = [size, size, *(index[tag] for _, tag in sentence), size]
            for u, v, t in zip(path, path[1:], path[2:], strict=False):
                pairs[v, t] += 1
                triples[u, v, t] += 1
        singles = pairs.sum(axis=0)
        self.unigram = singles[:size] / singles[:size].sum()
        strength = self.settings.bigram_strength
        self.bigram = with_prior(pairs, singles / singles.sum(), strength)
        self.trigram = with_prior(
            triples, self.bigram[None], self.settings.trigram_strength
        )

    def _make_states(self) -> None:
        """The tables that Viterbi reads. A trigram model is a bigram model whose states are pairs of tags."""
        size = len(self.tags)
        if self.settings.order == 2:
            self.last = np.arange(size)  # the tag of each state
            self.initial = self.bigram[size, :size]
            self.transition = self.bigram[:size, :size]
            self.final = self.bigram[:size, size]
        else:
            states = [(u, v) for u in range(size + 1) for v in range(size)]
            self.last = np.array([v for _, v in states])
            self.initial = np.zeros(len(states))
            self.transition = np.zeros((len(states), len(states)))
            self.final = np.zeros(len(states))
            for state, (u, v) in enumerate(states):
                self.final[state] = self.trigram[u, v, size]
                self.transition[state, v * size : (v + 1) * size] = self.trigram[
                    u, v, :size
                ]
                if u == size:
                    self.initial[state] = self.trigram[size, size, v]
        self.log_initial = safe_log(self.initial)
        self.log_transition = safe_log(self.transition)
        self.log_final = safe_log(self.final)

    def scores(self, words: Sequence[str]) -> np.ndarray:
        """scores[t, i] = P(tag i | word t) / P(tag i)."""
        rows = [self.lexicon.probabilities(word, t) for t, word in enumerate(words)]
        return np.array(rows) / self.unigram

    def tag(self, words: Sequence[str], confidence: bool = False) -> Tagged:
        """The best sequence of tags. With confidence, also the posterior of each chosen tag."""
        if not words:
            return Tagged([], None)
        scores = self.scores(words)
        best = hmm.viterbi(
            self.log_initial,
            self.log_transition,
            safe_log(scores)[:, self.last],
            self.log_final,
        )
        path = self.last[best.path]
        share = None
        if confidence:
            gamma = hmm.posteriors(
                self.initial, self.transition, scores[:, self.last], self.final
            ).gamma
            by_tag = np.zeros((len(words), len(self.tags)))
            for state, tag in enumerate(self.last):
                by_tag[:, tag] += gamma[:, state]
            share = by_tag[np.arange(len(words)), path]
        return Tagged([self.tags[i] for i in path], share)

    def log_score(self, words: Sequence[str], tags: Sequence[str]) -> float:
        """ln of what Viterbi maximises, for one sequence of tags, straight from the definition."""
        size = len(self.tags)
        index = {tag: i for i, tag in enumerate(self.tags)}
        path = [size, size, *(index[tag] for tag in tags), size]
        total = float(safe_log(self.scores(words))[range(len(words)), path[2:-1]].sum())
        for u, v, t in zip(path, path[1:], path[2:], strict=False):
            table = (
                self.bigram[v, t] if self.settings.order == 2 else self.trigram[u, v, t]
            )
            total += float(safe_log(table))
        return total
