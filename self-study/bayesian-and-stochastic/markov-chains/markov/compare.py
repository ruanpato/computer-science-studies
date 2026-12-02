"""A simulated value beside the exact one.

A correct simulation never gives the exact value. It misses by about one standard error, which shrinks like the
square root of the number of draws. The tolerance of every comparison here is LIMIT standard errors. A normal error
goes beyond 4.5 of them about 7 times in a million, so a right program passes with practically any seed, and one that
is wrong by more than a few standard errors does not.
"""

import math
from typing import NamedTuple

import numpy as np

LIMIT = 4.5


class Comparison(NamedTuple):
    name: str
    exact: float
    simulated: float
    error: float  # the standard error of the simulated value

    @property
    def distance(self) -> float:
        """How many standard errors apart; 0 when both agree to rounding, as when nothing is left to chance."""
        gap = abs(self.simulated - self.exact)
        if gap <= 1e-12 * max(1.0, abs(self.exact)):
            return 0.0
        return gap / self.error if self.error > 0 else math.inf

    @property
    def agrees(self) -> bool:
        return self.distance <= LIMIT


def proportion(name: str, exact: float, successes: np.ndarray) -> Comparison:
    """A probability and the share of independent trials where it happened; the error uses the exact value."""
    error = math.sqrt(exact * (1 - exact) / len(successes))
    return Comparison(name, exact, float(np.mean(successes)), error)


def mean(
    name: str, exact: float, values: np.ndarray, variance: float | None = None
) -> Comparison:
    """An expected value and the average of independent draws. Without their exact variance, the error uses the
    variance of the draws themselves."""
    spread = float(np.var(values, ddof=1)) if variance is None else variance
    return Comparison(
        name, exact, float(np.mean(values)), math.sqrt(spread / len(values))
    )
