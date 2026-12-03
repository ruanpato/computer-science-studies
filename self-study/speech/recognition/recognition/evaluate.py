"""Running the recognisers over the same recordings, and scoring what they wrote.

The two steps are apart: `run` gives a plain dictionary with the references, the transcripts and the times,
which can be saved as JSON, and `score` reads that dictionary. So a saved comparison can be scored again, with
another level of normalisation, without the models.

The interval of a rate is a percentile bootstrap over sentences: the sentences are drawn again, with
replacement, many times, and the rate of each draw is computed. Two recognisers that heard the same sentences
are compared on the same draws.
"""

import os
import platform
import statistics
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from recognition import normalise, wer
from recognition.audio import Audio
from recognition.recognisers import Recogniser

DRAWS = 5000
SEED = 120


def machine() -> dict:
    """The processor and the number of logical ones, as the container sees them."""
    name = platform.processor() or platform.machine()
    info = Path("/proc/cpuinfo")
    if info.is_file():
        for line in info.read_text(encoding="utf-8").splitlines():
            if line.startswith("model name"):
                name = line.split(":", 1)[1].strip()
                break
    return {
        "processor": name,
        "logical_processors": os.cpu_count(),
        "system": platform.system(),
        "python": platform.python_version(),
    }


def run(
    references: Sequence[str],
    heard: Sequence[Audio],
    recognisers: Sequence[Recogniser],
    repeat: int = 1,
    progress: Callable[[str], None] = lambda text: None,
) -> dict:
    """Every recogniser on every recording, `repeat` times, one recording after another in each round.

    Each time is the median of the rounds. `transcripts` are those of the first round, and `again` has those of
    the others: a recogniser may write something else when it hears the same recording again.
    """
    runs = []
    for recogniser in recognisers:
        progress(f"{recogniser.name}: {len(heard)} recordings")
        rounds = [
            [recogniser.transcribe(audio) for audio in heard] for _ in range(repeat)
        ]
        texts = [[t.text for t in found] for found in rounds]
        times = [
            round(statistics.median(t.seconds for t in tries), 4)
            for tries in zip(*rounds, strict=True)
        ]
        runs.append(
            {
                "recogniser": recogniser.name,
                "threads": recogniser.threads,
                "load_seconds": round(recogniser.load_seconds, 3),
                "repeat": repeat,
                "transcripts": texts[0],
                "again": texts[1:],
                "seconds": times,
            }
        )
    return {
        "machine": machine(),
        "references": list(references),
        "audio_seconds": [round(audio.seconds, 3) for audio in heard],
        "runs": runs,
    }


@dataclass(frozen=True)
class Score:
    recogniser: str
    steps: tuple[tuple[wer.Step, ...], ...]  # one alignment per recording

    @property
    def counts(self) -> list[wer.Counts]:
        return [wer.count(steps) for steps in self.steps]

    @property
    def total(self) -> wer.Counts:
        return wer.total(self.counts)

    def substitutions(self) -> Counter:
        """How often each word was taken for another."""
        return Counter(
            (step.reference, step.hypothesis)
            for steps in self.steps
            for step in steps
            if step.kind == wer.SUBSTITUTION
        )


def score(results: dict, level: str = normalise.NUMBERS) -> list[Score]:
    """The alignments of every run, with both sides normalised at the same level."""
    references = [normalise.normalise(t, level).split() for t in results["references"]]
    scores = []
    for found in results["runs"]:
        texts = [normalise.normalise(t, level).split() for t in found["transcripts"]]
        pairs = zip(references, texts, strict=True)
        steps = tuple(tuple(wer.align(r, h)) for r, h in pairs)
        scores.append(Score(found["recogniser"], steps))
    return scores


def rounds(results: dict, level: str = normalise.NUMBERS) -> list[list[float]]:
    """For each run, the rate of every round: one number per time that the recordings were heard."""
    rates = []
    for found in results["runs"]:
        each = [found["transcripts"], *found.get("again", [])]
        copies = {
            **results,
            "runs": [{"recogniser": "", "transcripts": texts} for texts in each],
        }
        rates.append([scored.total.rate for scored in score(copies, level)])
    return rates


def _draws(scored: Score, draws: int, seed: int) -> np.ndarray:
    """The rate of the collection in each draw of as many sentences as there are."""
    errors = np.array([c.errors for c in scored.counts])
    words = np.array([c.reference for c in scored.counts])
    source = np.random.default_rng(seed)
    chosen = source.integers(0, errors.size, (draws, errors.size))
    return errors[chosen].sum(axis=1) / np.maximum(words[chosen].sum(axis=1), 1)


def interval(
    scored: Score, draws: int = DRAWS, seed: int = SEED
) -> tuple[float, float]:
    """The middle 95% of the rates of the draws."""
    low, high = np.percentile(_draws(scored, draws, seed), [2.5, 97.5])
    return float(low), float(high)


def difference(
    first: Score, second: Score, draws: int = DRAWS, seed: int = SEED
) -> tuple[float, float, float]:
    """The rate of the first minus the rate of the second, and its interval on the same draws."""
    gaps = _draws(first, draws, seed) - _draws(second, draws, seed)
    low, high = np.percentile(gaps, [2.5, 97.5])
    return first.total.rate - second.total.rate, float(low), float(high)


def speed(found: dict, audio_seconds: Sequence[float]) -> tuple[float, float]:
    """The recognition time of a run and its real-time factor, over all the recordings."""
    seconds = sum(found["seconds"])
    return seconds, seconds / sum(audio_seconds)
