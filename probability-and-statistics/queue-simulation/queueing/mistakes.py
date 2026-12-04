"""Five ways to turn the same customers into a 95% interval for the mean wait, and how often each one holds it.

Every recipe gets the same M/M/1 customers: the same gaps and the same services. What changes is where the queue starts again from
empty, what is thrown away, and what counts as one independent observation. In a simulation the true mean is known, so the share of
the intervals that hold it can be counted over many experiments.
"""

import math
from dataclasses import dataclass
from functools import cache

import numpy as np

from montecarlo.distributions import Exponential
from montecarlo.intervals import centre_and_half, t_value, z_value
from montecarlo.limit import batches
from montecarlo.special import normal_cdf
from queueing import theory
from queueing.experiment import Queue
from queueing.recursion import lindley

CUSTOMERS = 40_000  # of one experiment
RUNS = 20
SHORT = 200  # customers of a run that is too short


@dataclass(frozen=True)
class Recipe:
    name: str
    runs: int  # how many times the queue starts from empty
    thrown: bool  # whether the customers of the warm-up are thrown away
    batches: int  # the pieces of each run; 0 when every wait counts as an observation


RECIPES = (
    Recipe("one run, each wait as independent", 1, False, 0),
    Recipe("200 short runs, from empty", CUSTOMERS // SHORT, False, 1),
    Recipe("20 runs, from empty", RUNS, False, 1),
    Recipe("20 runs, after a warm-up", RUNS, True, 1),
    Recipe("one run, a warm-up, 20 batches", 1, True, RUNS),
)


@dataclass(frozen=True)
class Verdict:
    name: str
    mean: float  # of the centres of the intervals
    half: float  # the mean half width
    covered: float
    experiments: int

    @property
    def error(self) -> float:
        """The standard error of the share."""
        return math.sqrt(self.covered * (1 - self.covered) / self.experiments)


def observations(recipe: Recipe, waits: np.ndarray, warm_up: int) -> np.ndarray:
    """From waits[experiment, run, customer] to what the recipe takes for independent observations, one row per experiment."""
    if recipe.thrown:
        waits = waits[..., warm_up:]
    if recipe.batches:
        size = waits.shape[-1] // recipe.batches
        pieces = waits[..., : size * recipe.batches]
        waits = pieces.reshape(*waits.shape[:-1], recipe.batches, size).mean(axis=-1)
    return waits.reshape(len(waits), -1)


@cache
def study(load: float, count: int, level: float, seed: int) -> tuple[Verdict, ...]:
    """`count` experiments with every recipe, at a service rate of 1."""
    queue = Queue(load)
    if not 0 < load < 1:
        raise ValueError(f"the load must be between 0 and 1, not {load:g}")
    warm_up = round(load * queue.warm_up)
    if warm_up * 2 > CUSTOMERS // RUNS:
        raise ValueError(
            f"at a load of {load:g} the warm-up takes {warm_up} customers, and a run here has {CUSTOMERS // RUNS}"
        )
    truth = queue.theory.waiting
    centres = {one: [] for one in RECIPES}
    halves = {one: [] for one in RECIPES}
    rng = np.random.default_rng(seed)
    for some in batches(count, CUSTOMERS):
        gaps = Exponential(load).sample((some, CUSTOMERS), rng)
        services = Exponential(1.0).sample((some, CUSTOMERS), rng)
        for one in RECIPES:
            shape = (some, one.runs, -1)
            waits = lindley(gaps.reshape(shape), services.reshape(shape))
            seen = observations(one, waits, warm_up)
            centre, error = centre_and_half(seen)
            centres[one].append(centre)
            # With thousands of observations the t is the normal.
            many = seen.shape[-1] > 1000
            factor = z_value(level) if many else t_value(level, seen.shape[-1] - 1)
            halves[one].append(factor * error)
    found = []
    for one in RECIPES:
        centre, half = np.concatenate(centres[one]), np.concatenate(halves[one])
        held = np.abs(centre - truth) <= half
        found.append(
            Verdict(
                one.name,
                float(centre.mean()),
                float(half.mean()),
                float(held.mean()),
                count,
            )
        )
    return tuple(found)


def coverage(
    load: float, customers: int, count: int, level: float, seed: int
) -> Verdict:
    """The right recipe, RUNS runs after a warm-up, with as many customers in each run as the caller wants."""
    queue = Queue(load)
    warm_up = math.ceil(load * queue.warm_up)
    truth, rng = queue.theory.waiting, np.random.default_rng(seed)
    centres, halves = [], []
    for some in batches(count, RUNS * (warm_up + customers)):
        shape = (some, RUNS, warm_up + customers)
        gaps = Exponential(load).sample(shape, rng)
        waits = lindley(gaps, Exponential(1.0).sample(shape, rng))[..., warm_up:]
        centre, error = centre_and_half(waits.mean(axis=-1))
        centres.append(centre)
        halves.append(t_value(level, RUNS - 1) * error)
    centre, half = np.concatenate(centres), np.concatenate(halves)
    held = np.abs(centre - truth) <= half
    return Verdict(
        f"{customers:,}",
        float(centre.mean()),
        float(half.mean()),
        float(held.mean()),
        count,
    )


def pretended_coverage(load: float, level: float) -> float:
    """What the first recipe has to give in a long run: its interval is too narrow by the root of the ratio between the variance
    that one wait has and the one that a wait among its neighbours is worth."""
    ratio = math.sqrt(theory.waits_variance(load) / theory.waits_settling(load))
    return float(2 * normal_cdf(z_value(level) * ratio) - 1)
