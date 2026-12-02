"""The number of topics, from the NPMI coherence averaged over several seeds.

The coherence of one number changes with the seed, so a difference smaller than that change decides nothing.
The choice is the fewest topics whose mean is within one standard error of the highest mean, with the standard
error taken from the variance between seeds, averaged over all the numbers tried.

Each pair of a number of topics and a seed is fitted on its own, in its own process when jobs is above 1.
The result does not depend on jobs.
"""

from collections.abc import Callable, Sequence
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass

import numpy as np
from scipy import sparse

from newstopics import gibbs
from newstopics.coherence import (
    document_counts,
    npmi_coherence,
    umass_coherence,
    window_counts,
)
from newstopics.model import Corpus, sizes, top_words

GRID = (10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 130, 160)
SEEDS = (102, 103, 104)


@dataclass(frozen=True)
class Candidate:
    topics: int
    npmi: tuple[float, ...]
    umass: tuple[float, ...]
    smallest: int
    largest: int

    @property
    def mean(self) -> float:
        return float(np.mean(self.npmi))

    @property
    def spread(self) -> float:
        """The standard deviation between seeds."""
        return float(np.std(self.npmi, ddof=1)) if len(self.npmi) > 1 else 0.0


def _run(
    matrix: sparse.csr_array, settings: gibbs.Settings, words: list[str]
) -> tuple[list[list[str]], np.ndarray]:
    result = gibbs.fit(matrix, settings)
    return top_words(result.topic_word, words), sizes(result.document_topic)


def try_numbers(
    corpus: Corpus,
    grid: Sequence[int] = GRID,
    seeds: Sequence[int] = SEEDS,
    jobs: int = 1,
    progress: Callable[[int, int], None] | None = None,
    **settings,
) -> list[Candidate]:
    """Fit every number of topics with every seed and measure the coherence of their words."""
    runs = [
        gibbs.Settings(topics, seed, **settings) for topics in grid for seed in seeds
    ]
    words = corpus.dictionary.words
    found: dict[gibbs.Settings, tuple[list[list[str]], np.ndarray]] = {}
    if jobs > 1:
        with ProcessPoolExecutor(jobs) as pool:
            waiting = {pool.submit(_run, corpus.matrix, s, words): s for s in runs}
            for future in as_completed(waiting):
                found[waiting[future]] = future.result()
                if progress:
                    progress(len(found), len(runs))
    else:
        for s in runs:
            found[s] = _run(corpus.matrix, s, words)
            if progress:
                progress(len(found), len(runs))

    vocabulary = {w for tops, _ in found.values() for top in tops for w in top}
    windows = window_counts(corpus.documents, vocabulary)
    held = document_counts(corpus.documents, vocabulary)
    candidates = []
    for topics in grid:
        mine = [found[s] for s in runs if s.topics == topics]
        candidates.append(
            Candidate(
                topics,
                tuple(
                    float(np.mean([npmi_coherence(t, windows) for t in tops]))
                    for tops, _ in mine
                ),
                tuple(
                    float(np.mean([umass_coherence(t, held) for t in tops]))
                    for tops, _ in mine
                ),
                min(int(n.min()) for _, n in mine),
                max(int(n.max()) for _, n in mine),
            )
        )
    return candidates


def standard_error(candidates: Sequence[Candidate]) -> float:
    """The standard error of a mean over the seeds, from the variance between seeds of every candidate."""
    variance = float(np.mean([c.spread**2 for c in candidates]))
    return (variance / len(candidates[0].npmi)) ** 0.5


def highest(candidates: Sequence[Candidate]) -> Candidate:
    return min(candidates, key=lambda c: (-c.mean, c.topics))


def best(candidates: Sequence[Candidate]) -> Candidate:
    """The fewest topics whose mean coherence is within one standard error of the highest."""
    limit = highest(candidates).mean - standard_error(candidates)
    return min((c for c in candidates if c.mean >= limit), key=lambda c: c.topics)
