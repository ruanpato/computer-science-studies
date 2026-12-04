"""Service times with a given mean and more or less luck in them.

What matters to the line, besides the mean, is the squared coefficient of variation: the variance over the squared mean. It is 0
when every service takes the same time, 1 for the exponential, and above 1 when a few services are very long.
"""

import math
from dataclasses import dataclass
from typing import Protocol

import numpy as np

from montecarlo.distributions import Exponential


class Service(Protocol):
    mean: float
    variation: float  # variance / mean^2

    def sample(self, size: int, rng: np.random.Generator) -> np.ndarray: ...


def second_moment(service: Service) -> float:
    return service.mean**2 * (1 + service.variation)


@dataclass(frozen=True)
class Memoryless:
    """The M of M/M/c: the exponential of the work on Monte Carlo, -ln(1 - U) / rate."""

    mean: float
    variation = 1.0

    def sample(self, size: int, rng: np.random.Generator) -> np.ndarray:
        return Exponential(1 / self.mean).sample(size, rng)


@dataclass(frozen=True)
class Constant:
    """The D of M/D/1: a machine that always takes the same time."""

    mean: float
    variation = 0.0

    def sample(self, size: int, rng: np.random.Generator) -> np.ndarray:
        del rng
        return np.full(size, self.mean)


@dataclass(frozen=True)
class Stages:
    """The Erlang distribution: a service of four stages, one after the other, each of them exponential."""

    mean: float
    stages = 4
    variation = 1 / stages

    def sample(self, size: int, rng: np.random.Generator) -> np.ndarray:
        stage = Exponential(self.stages / self.mean)
        return stage.sample((size, self.stages), rng).sum(axis=1)


@dataclass(frozen=True)
class Mixture:
    """Two kinds of customer: many quick ones and a few who brought every form since 1987. Each kind is exponential, and each
    brings half of the work."""

    mean: float
    variation = 4.0

    @property
    def quick(self) -> float:
        """The share of the quick ones, which makes the variation the one above."""
        return (1 + math.sqrt((self.variation - 1) / (self.variation + 1))) / 2

    def sample(self, size: int, rng: np.random.Generator) -> np.ndarray:
        is_quick = rng.random(size) < self.quick
        means = np.where(
            is_quick, self.mean / (2 * self.quick), self.mean / (2 * (1 - self.quick))
        )
        return means * Exponential(1.0).sample(size, rng)


LAWS = {
    "exponential": Memoryless,
    "constant": Constant,
    "erlang": Stages,
    "mixture": Mixture,
}
# The letter of each one in Kendall's notation, where G is any other.
LETTERS = {"exponential": "M", "constant": "D", "erlang": "E4", "mixture": "H2"}
