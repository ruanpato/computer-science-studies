"""Confidence intervals for a mean and for a proportion, and how often each one holds the truth.

A 95% confidence interval is a recipe: of all the samples that could have come, 95 in 100 give an interval that holds the
true value. That is a promise about the recipe, and a simulation can check it, because there the true value is known.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from beta_binomial.intervals import clopper_pearson as clopper_pearson_one
from montecarlo.distributions import Binomial, Distribution
from montecarlo.limit import batches
from montecarlo.special import normal_quantile, t_quantile, t_two_sided

Interval = tuple[np.ndarray, np.ndarray]
MeanRecipe = Callable[[np.ndarray, float, float], Interval]
ProportionRecipe = Callable[[np.ndarray, int, float], Interval]


def check_level(level: float) -> None:
    if not 0 < level < 1:
        raise ValueError(f"the level must be between 0 and 1, not {level:g}")


def z_value(level: float) -> float:
    """1.96 for 95%: a standard normal is within it, on both sides, with probability `level`."""
    check_level(level)
    return normal_quantile((1 + level) / 2)


def t_value(level: float, freedom: int) -> float:
    check_level(level)
    if freedom < 1:
        raise ValueError("the t needs a sample of 2 or more")
    return t_quantile((1 + level) / 2, freedom)


def centre_and_half(data: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The mean of each sample, and its standard error s / sqrt(n), with s from the sample itself."""
    size = data.shape[-1]
    if size < 2:
        raise ValueError("the standard deviation needs a sample of 2 or more")
    return data.mean(axis=-1), data.std(axis=-1, ddof=1) / math.sqrt(size)


def mean_known_sigma(data: np.ndarray, sigma: float, level: float) -> Interval:
    """mean +- z sigma / sqrt(n), when somebody knows sigma."""
    if not sigma > 0:
        raise ValueError(f"sigma must be above 0, not {sigma:g}")
    centre = data.mean(axis=-1)
    half = z_value(level) * sigma / math.sqrt(data.shape[-1])
    return centre - half, centre + half


def mean_borrowed_sigma(data: np.ndarray, sigma: float, level: float) -> Interval:
    """mean +- z s / sqrt(n): the s of the sample in the place of sigma, and still the z. It is too narrow."""
    centre, error = centre_and_half(data)
    return centre - z_value(level) * error, centre + z_value(level) * error


def mean_t(data: np.ndarray, sigma: float, level: float) -> Interval:
    """mean +- t s / sqrt(n): a wider factor, because s is uncertain too."""
    centre, error = centre_and_half(data)
    factor = t_value(level, data.shape[-1] - 1)
    return centre - factor * error, centre + factor * error


MEAN_RECIPES: dict[str, MeanRecipe] = {
    "known sigma": mean_known_sigma,
    "z with s": mean_borrowed_sigma,
    "t": mean_t,
}


def wald(successes: np.ndarray, trials: int, level: float) -> Interval:
    """share +- z sqrt(share (1 - share) / n), the usual one. With no success, or only successes, its width is 0."""
    share = np.asarray(successes) / trials
    half = z_value(level) * np.sqrt(share * (1 - share) / trials)
    return share - half, share + half


def wilson(successes: np.ndarray, trials: int, level: float) -> Interval:
    """Every p that the z test does not reject: the p with |share - p| <= z sqrt(p (1 - p) / n)."""
    z = z_value(level)
    x = np.asarray(successes, dtype=float)
    centre = (x + z * z / 2) / (trials + z * z)
    half = z / (trials + z * z) * np.sqrt(x * (trials - x) / trials + z * z / 4)
    # At the ends the formula gives 0 or 1, and rounding may miss them by a hair.
    lower = np.where(x == 0, 0.0, centre - half)
    return lower, np.where(x == trials, 1.0, centre + half)


def clopper_pearson(successes: np.ndarray, trials: int, level: float) -> Interval:
    """Every p that neither exact binomial tail rejects, from the work on the Beta-Binomial model."""
    values, place = np.unique(np.asarray(successes), return_inverse=True)
    found = [clopper_pearson_one(int(x), trials, level) for x in values]
    lower = np.array([one.lower for one in found])
    upper = np.array([one.upper for one in found])
    return lower[place], upper[place]


PROPORTION_RECIPES: dict[str, ProportionRecipe] = {
    "Wald": wald,
    "Wilson": wilson,
    "Clopper-Pearson": clopper_pearson,
}


@dataclass(frozen=True)
class Coverage:
    """How often the intervals of a recipe hold the truth, and how wide they are."""

    name: str
    covered: float
    width: float
    repeats: int
    exact: float = math.nan  # when there is another way to know it

    @property
    def error(self) -> float:
        """The standard error of the share, sqrt(c (1 - c) / repeats), with the exact share when there is one."""
        share = self.exact if math.isfinite(self.exact) else self.covered
        return math.sqrt(share * (1 - share) / self.repeats)


def holds(interval: Interval, truth: float) -> np.ndarray:
    return (interval[0] <= truth) & (truth <= interval[1])


def exact_mean_coverage(name: str, size: int, level: float) -> float:
    """For normal data the first and the last recipe keep their promise exactly. The one in the middle holds the mean when
    |T| <= z, with T a Student t with n - 1 degrees of freedom."""
    if name == "z with s":
        return 1 - t_two_sided(z_value(level), size - 1)
    return level


def mean_coverage(
    one: Distribution, size: int, level: float, repeats: int, rng: np.random.Generator
) -> list[Coverage]:
    """The three recipes on the same samples."""
    normal = one.name == "normal"
    held = dict.fromkeys(MEAN_RECIPES, 0)
    width = dict.fromkeys(MEAN_RECIPES, 0.0)
    for count in batches(repeats, size):
        data = one.sample((count, size), rng)
        for name, recipe in MEAN_RECIPES.items():
            found = recipe(data, math.sqrt(one.variance), level)
            held[name] += int(holds(found, one.mean).sum())
            width[name] += float((found[1] - found[0]).sum())
    return [
        Coverage(
            name,
            held[name] / repeats,
            width[name] / repeats,
            repeats,
            exact_mean_coverage(name, size, level) if normal else math.nan,
        )
        for name in MEAN_RECIPES
    ]


def exact_proportion_coverage(name: str, trials: int, p: float, level: float) -> float:
    """The sum of the probabilities of the counts whose interval holds p."""
    counts = Binomial(trials, p)
    # The others have a probability of 1e-16 or less, and Clopper-Pearson takes a while for each one.
    likely = np.flatnonzero(counts.probabilities > 1e-16)
    every = PROPORTION_RECIPES[name](likely, trials, level)
    return float(counts.probabilities[likely][holds(every, p)].sum())


def proportion_coverage(
    trials: int, p: float, level: float, repeats: int, rng: np.random.Generator
) -> list[Coverage]:
    """The three recipes on the same counts, with their exact coverage."""
    drawn = Binomial(trials, p).sample(repeats, rng)
    found = []
    for name, recipe in PROPORTION_RECIPES.items():
        interval = recipe(drawn, trials, level)
        found.append(
            Coverage(
                name,
                float(holds(interval, p).mean()),
                float((interval[1] - interval[0]).mean()),
                repeats,
                exact_proportion_coverage(name, trials, p, level),
            )
        )
    return found
