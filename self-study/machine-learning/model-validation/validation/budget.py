"""Grid search against random search with the same number of settings.

The settings are the degree of a polynomial, from 1 to 15, and the penalty alpha of Ridge, from 10^-6 to
10^2, on the rooster's crows. The truth is known, so the risk of the setting each search picks is too.
"""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from validation.crossval import MSE, Candidate, search
from validation.data import rooster, rooster_risk
from validation.folds import KFold
from validation.models import Polynomial

DEGREES = (1, 15)
LOG_ALPHAS = (-6.0, 2.0)
Setting = tuple[int, float]


def _degree(u: float) -> int:
    """The degree at the share u of the range, each degree taking an equal slice of [0, 1)."""
    low, high = DEGREES
    return low + min(int(u * (high - low + 1)), high - low)


def _alpha(u: float) -> float:
    low, high = LOG_ALPHAS
    return float(10.0 ** (low + u * (high - low)))


def grid_settings(side: int) -> list[Setting]:
    """side x side settings, at the middles of `side` equal slices of each range."""
    middles = (np.arange(side) + 0.5) / side
    return [(_degree(u), _alpha(v)) for u in middles for v in middles]


def random_settings(budget: int, seed) -> list[Setting]:
    """`budget` settings drawn uniformly: the degree, and the logarithm of alpha."""
    draws = np.random.default_rng(seed).random((budget, 2))
    return [(_degree(u), _alpha(v)) for u, v in draws]


def risk(setting: Setting, x: np.ndarray, y: np.ndarray) -> float:
    """The expected squared error, on a new crow, of the setting fitted on all the data."""
    return rooster_risk(Polynomial(*setting).fit(x, y).predict)


@dataclass(frozen=True)
class BudgetRow:
    """For one budget, the risk of the setting each search picked on each dataset."""

    budget: int
    grid: np.ndarray
    random: np.ndarray


def compare(
    sides: Sequence[int] = (2, 3, 4, 5),
    datasets: int = 40,
    n: int = 40,
    seed: int = 300,
) -> list[BudgetRow]:
    """Both searches on the same datasets and the same five folds, with side^2 settings each."""
    rows = []
    for side in sides:
        budget = side * side
        picked: dict[str, list[float]] = {"grid": [], "random": []}
        for s in range(datasets):
            x, y = rooster(n, seed + s)
            for name, settings in (
                ("grid", grid_settings(side)),
                ("random", random_settings(budget, (seed + s, budget))),
            ):
                options = [
                    Candidate(
                        str(setting), lambda setting=setting: Polynomial(*setting)
                    )
                    for setting in settings
                ]
                found = search(options, x, y, KFold(5, seed + s), MSE)
                picked[name].append(risk(settings[found.chosen], x, y))
        rows.append(
            BudgetRow(budget, np.array(picked["grid"]), np.array(picked["random"]))
        )
    return rows
