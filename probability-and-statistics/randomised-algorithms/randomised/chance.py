"""How far from the theory a right program may be, computed and not guessed.

A statistical test rejects a right program now and then. Here that probability is chosen first, and the tolerance
follows from it: FAILURE is the most that one check fails by bad luck, over all the seeds. The intervals come from exact
tails or from proven bounds, and not from the normal approximation.
"""

import math
from collections.abc import Iterable, Sequence
from typing import NamedTuple

# One check in a million, at most, rejects a right program.
FAILURE = 1e-6


class Check(NamedTuple):
    """A measured value, what the theory says, and the interval where a right program stays."""

    name: str
    measured: float
    expected: float
    low: float
    high: float

    @property
    def ok(self) -> bool:
        return self.low <= self.measured <= self.high


def log_choose(n: int, k: int) -> float:
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def binomial_pmf(trials: int, p: float, k: int) -> float:
    """P(X = k) for a binomial X."""
    if not 0 < p < 1:
        return float(k == (trials if p >= 1 else 0))
    log = log_choose(trials, k) + k * math.log(p) + (trials - k) * math.log1p(-p)
    return math.exp(log)


def interval(pmf: Iterable[tuple[int, float]], failure: float) -> tuple[int, int]:
    """The shortest [low, high] that leaves at most failure / 2 on each side of an integer law.

    The pairs (value, probability) come in increasing order of the value.
    """
    pairs = list(pmf)
    low = trimmed(pairs, failure / 2)
    return low, trimmed(pairs[::-1], failure / 2)


def trimmed(pairs: Sequence[tuple[int, float]], share: float) -> int:
    """The first value that cannot be dropped from this end without losing more than share."""
    lost = 0.0
    for value, probability in pairs:
        lost += probability
        if lost > share:
            return value
    raise ValueError("the probabilities do not add up to 1")


def binomial_interval(
    trials: int, p: float, failure: float = FAILURE
) -> tuple[int, int]:
    """The counts that a binomial takes, except with probability at most failure."""
    if trials < 1:
        raise ValueError("a binomial needs at least one trial")
    # Nothing below 1e-30 matters. By Bernstein's inequality it starts after this many counts.
    spread = math.sqrt(trials * p * (1 - p))
    reach = math.ceil(12 * spread + 60)
    middle = round(trials * p)
    first, last = max(0, middle - reach), min(trials, middle + reach)
    return interval(
        ((k, binomial_pmf(trials, p, k)) for k in range(first, last + 1)), failure
    )


def proportion(
    name: str, successes: int, trials: int, p: float, failure: float = FAILURE
) -> Check:
    """A share of independent trials beside the probability of a success."""
    low, high = binomial_interval(trials, p, failure)
    return Check(name, successes / trials, p, low / trials, high / trials)


def even_counts(
    name: str, counts: Sequence[int], runs: int, p: float, failure: float = FAILURE
) -> Check:
    """Many counts that should all have the same probability p in each run.

    The check looks at the count that is farthest from its mean. The counts depend on each other, and it does not matter:
    the probability that any of them leaves its interval is at most the sum over them.
    """
    low, high = binomial_interval(runs, p, failure / len(counts))
    worst = max(counts, key=lambda count: abs(count - runs * p))
    return Check(name, worst, runs * p, low, high)
