"""How often each interval holds the true proportion p: exactly, by summing the binomial distribution, and by a
simulation that a seed makes reproducible.

For n trials there are only n + 1 possible outcomes, so each method has only n + 1 intervals. The exact
coverage at p adds P(X = x) over the x whose interval holds p; the simulation draws X many times and counts.
"""

from collections.abc import Callable
from dataclasses import dataclass
from math import sqrt
from random import Random

from beta_binomial.beta import Beta
from beta_binomial.intervals import Interval, clopper_pearson, credible, wald, wilson
from beta_binomial.special import binomial_pmf

Method = Callable[[int, int, float], Interval]


def jeffreys(successes: int, trials: int, level: float = 0.95) -> Interval:
    """The equal-tailed credible interval of the Jeffreys prior Beta(1/2, 1/2)."""
    interval = credible(Beta(0.5, 0.5), successes, trials, level)
    return Interval("Jeffreys", interval.lower, interval.upper)


def uniform(successes: int, trials: int, level: float = 0.95) -> Interval:
    """The equal-tailed credible interval of the uniform prior Beta(1, 1)."""
    interval = credible(Beta(1.0, 1.0), successes, trials, level)
    return Interval("uniform prior", interval.lower, interval.upper)


METHODS: dict[str, Method] = {
    "Wald": wald,
    "Wilson": wilson,
    "Clopper-Pearson": clopper_pearson,
    "Jeffreys": jeffreys,
    "uniform prior": uniform,
}


@dataclass(frozen=True)
class Coverage:
    p: float
    exact: dict[str, float]
    simulated: dict[str, float]


def intervals_of(method: Method, trials: int, level: float) -> list[Interval]:
    """The interval of the method for each outcome x = 0, 1, ..., n."""
    return [method(x, trials, level) for x in range(trials + 1)]


def exact_coverage(intervals: list[Interval], p: float) -> float:
    trials = len(intervals) - 1
    return sum(
        binomial_pmf(trials, x, p)
        for x, interval in enumerate(intervals)
        if interval.contains(p)
    )


def standard_error(coverage: float, draws: int) -> float:
    """The standard error of a simulated proportion: sqrt(c (1 - c) / draws)."""
    return sqrt(coverage * (1.0 - coverage) / draws)


def coverage_curve(
    trials: int,
    ps: list[float],
    level: float = 0.95,
    draws: int = 2000,
    seed: int = 2026,
) -> list[Coverage]:
    """Exact and simulated coverage of every method at each p; the same seed gives the same draws."""
    rng = Random(seed)
    tables = {
        name: intervals_of(method, trials, level) for name, method in METHODS.items()
    }
    rows = []
    for p in ps:
        outcomes = [rng.binomialvariate(trials, p) for _ in range(draws)]
        rows.append(
            Coverage(
                p,
                {name: exact_coverage(table, p) for name, table in tables.items()},
                {
                    name: sum(table[x].contains(p) for x in outcomes) / draws
                    for name, table in tables.items()
                },
            )
        )
    return rows
