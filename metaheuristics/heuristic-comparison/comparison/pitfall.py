"""What happens when the runs on one instance are taken for pairs: a simulation in which nobody is better."""

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from comparison.wilcoxon import distribution


@dataclass(frozen=True)
class Alarms:
    """How often a test says that two equal techniques differ."""

    runs: int
    per_instance: float
    per_run: float


def limit(pairs: int, level: Fraction) -> tuple[int, Fraction]:
    """The largest smaller sum that the exact test rejects, or -1, and the true probability of rejecting."""
    counts = distribution(range(1, pairs + 1))[::2]
    allowed = level / 2 * 2**pairs
    reached, last = 0, -1
    while reached + counts[last + 1] <= allowed:
        last += 1
        reached += counts[last]
    return last, Fraction(2 * reached, 2**pairs)


def smaller_sums(differences: np.ndarray) -> np.ndarray:
    """The smaller of the two sums of ranks, for each row of different numbers."""
    ranks = np.abs(differences).argsort(axis=1).argsort(axis=1) + 1
    plus = np.where(differences > 0, ranks, 0).sum(axis=1)
    size = differences.shape[1]
    return np.minimum(plus, size * (size + 1) // 2 - plus)


def simulate(
    instances: int,
    runs: Sequence[int],
    spread: float,
    repeats: int,
    level: Fraction,
    seed: int,
) -> list[Alarms]:
    """Two techniques of which none is better over the instances, and each one is better on some of them.

    On each instance they differ by a normal number around 0, whose size is the spread, and each run adds a standard
    normal number of its own. One test takes the medians of the runs of each instance, the other one every run.
    """
    found = []
    for count in runs:
        rng = np.random.default_rng([seed, count])
        rejected = np.zeros(2)
        left = repeats
        few, _ = limit(instances, level)
        many, _ = limit(instances * count, level)
        while left:
            part = min(left, 500)
            left -= part
            ahead = spread * rng.standard_normal((part, instances, 1))
            one = ahead + rng.standard_normal((part, instances, count))
            other = rng.standard_normal((part, instances, count))
            medians = np.median(one, axis=2) - np.median(other, axis=2)
            every = (one - other).reshape(part, instances * count)
            rejected += (
                (smaller_sums(medians) <= few).sum(),
                (smaller_sums(every) <= many).sum(),
            )
        found.append(Alarms(count, *(rejected / repeats).tolist()))
    return found
