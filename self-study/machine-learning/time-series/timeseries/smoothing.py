"""Exponential smoothing with an additive trend and an additive season (Holt-Winters), written from its recursions."""

from dataclasses import dataclass, replace

import numpy as np
from scipy.optimize import minimize

from timeseries.forecast import Forecast

# The search keeps the weights inside these limits: at 0 a part never learns, at 1 it forgets everything else.
LIMITS = (1e-4, 0.9999)
FIRST_GUESS = (0.3, 0.01, 0.1)


@dataclass(frozen=True)
class HoltWinters:
    """The weights, and the level, the slope and the season that they reach at the end of a series.

    `season[0]` belongs to the next value to come. `sigma` is the root of the mean squared error one step ahead.
    """

    alpha: float
    beta: float
    gamma: float
    level: float
    slope: float
    season: tuple[float, ...]
    sigma: float = 0.0

    @property
    def period(self) -> int:
        return len(self.season)


def starting_state(y: np.ndarray, period: int) -> tuple[float, float, tuple[float, ...]]:
    """A level, a slope and a season from the first two cycles: their means, what separates them, and what each hour
    of both is away from the line between them."""
    if len(y) < 2 * period:
        raise ValueError(
            f"a period of {period} needs {2 * period} values at least, and the series has {len(y)}"
        )
    cycles = np.asarray(y[: 2 * period], dtype=float).reshape(2, period)
    slope = float(cycles[1].mean() - cycles[0].mean()) / period
    level = float(cycles[0].mean()) - slope * (period + 1) / 2
    line = level + slope * np.arange(1, 2 * period + 1).reshape(2, period)
    season = (cycles - line).mean(axis=0)
    return level, slope, tuple((season - season.mean()).tolist())


def smooth(y: np.ndarray, model: HoltWinters) -> tuple[HoltWinters, np.ndarray]:
    """Runs the recursions over a series from the state of the model; returns the state at its end and the errors one
    step ahead.

    With e the error of the forecast level + slope + season made one step before:

        level  <- level + slope + alpha e
        slope  <- slope + alpha beta e
        season <- season + gamma e
    """
    alpha, gamma = model.alpha, model.gamma
    alpha_beta = model.alpha * model.beta
    level, slope, season, period = model.level, model.slope, list(model.season), model.period
    errors = []
    place = 0
    for value in np.asarray(y, dtype=float).tolist():
        error = value - (level + slope + season[place])
        level += slope + alpha * error
        slope += alpha_beta * error
        season[place] += gamma * error
        place = place + 1 if place + 1 < period else 0
        errors.append(error)
    seen = np.array(errors)
    end = replace(model, level=level, slope=slope, season=tuple(season[place:] + season[:place]))
    return end, seen


def fit(y: np.ndarray, period: int) -> HoltWinters:
    """The weights with the smallest squared error one step ahead, and the state that they reach at the end of y."""
    level, slope, season = starting_state(y, period)

    def model(weights: np.ndarray) -> HoltWinters:
        return HoltWinters(*(float(w) for w in weights), level, slope, season)

    variance = float(np.var(y)) or 1.0

    def loss(weights: np.ndarray) -> float:
        _, errors = smooth(y, model(weights))
        return float(errors @ errors) / len(errors) / variance

    found = minimize(loss, np.array(FIRST_GUESS), method="L-BFGS-B", bounds=[LIMITS] * 3)
    end, errors = smooth(y, model(found.x))
    return replace(end, sigma=float(np.sqrt(np.mean(errors**2))))


def error_growth(model: HoltWinters, horizon: int) -> np.ndarray:
    """How much the standard deviation of the error grows with the steps ahead, 1 at the first one.

    An error j steps back changed the level by alpha, the slope by alpha beta, j times over, and the season by gamma
    when that season comes again: the variance at h steps adds the squares of those changes for j from 1 to h - 1.
    """
    steps = np.arange(1, horizon)
    change = model.alpha * (1.0 + model.beta * steps) + model.gamma * (steps % model.period == 0)
    return np.sqrt(1.0 + np.concatenate([[0.0], np.cumsum(change**2)]))


def forecast(model: HoltWinters, horizon: int) -> Forecast:
    steps = np.arange(1, horizon + 1)
    season = np.array(model.season)[(steps - 1) % model.period]
    return Forecast(model.level + model.slope * steps + season, model.sigma * error_growth(model, horizon))
