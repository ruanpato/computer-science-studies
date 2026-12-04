"""Backtesting with a rolling origin: each model forecasts from many moments of the past, knowing only what came before
each one, and is compared with what came after."""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from timeseries.forecast import Forecast, mean_absolute_error, root_mean_squared_error
from timeseries.models import WEEK, Model

LEVELS = (0.80, 0.95)


@dataclass(frozen=True)
class Plan:
    """Where the origins are. An origin is the position of the first value to forecast.

    `window` values before it are the history; `step` separates two origins; every `refit` origins the models learn
    again, and between those they keep what they learnt and only read the newer values.
    """

    window: int = 8 * WEEK
    horizon: int = 24
    step: int = 8 * 24
    origins: int = 45
    refit: int = 9

    def positions(self, length: int) -> list[int]:
        """The last origins that fit: the final one has its whole horizon inside the series."""
        last = length - self.horizon
        found = [last - self.step * back for back in range(self.origins)][::-1]
        if min(self.window, self.horizon, self.step, self.origins, self.refit) < 1:
            raise ValueError("the window, the horizon, the step, the origins and the refit are 1 or more")
        if found[0] < self.window:
            needed = self.window + self.step * (self.origins - 1) + self.horizon
            raise ValueError(f"this plan needs {needed} values, and the series has {length}")
        return found


@dataclass(frozen=True)
class Result:
    """What one model forecast at each origin: one row per origin, one column per step ahead."""

    name: str
    origins: list[int]
    actual: np.ndarray
    mean: np.ndarray
    deviation: np.ndarray
    scale: np.ndarray

    @property
    def mae(self) -> float:
        return mean_absolute_error(self.actual, self.mean)

    @property
    def rmse(self) -> float:
        return root_mean_squared_error(self.actual, self.mean)

    @property
    def mase(self) -> float:
        """The mean absolute error over that of the seasonal naive, one cycle ahead, inside each history."""
        return float(np.mean(np.abs(self.actual - self.mean).mean(axis=1) / self.scale))

    def coverage(self, level: float) -> float:
        low, high = Forecast(self.mean, self.deviation).interval(level)
        return float(np.mean((low <= self.actual) & (self.actual <= high)))

    def width(self, level: float) -> float:
        low, high = Forecast(self.mean, self.deviation).interval(level)
        return float(np.mean(high - low))

    def by_step(self) -> np.ndarray:
        return np.abs(self.actual - self.mean).mean(axis=0)

    def wins_over(self, other: "Result") -> int:
        """The origins where the mean absolute error of this model is below that of the other one."""
        mine = np.abs(self.actual - self.mean).mean(axis=1)
        theirs = np.abs(other.actual - other.mean).mean(axis=1)
        return int((mine < theirs).sum())


def backtest(series: np.ndarray, models: Sequence[Model], plan: Plan) -> list[Result]:
    series = np.asarray(series, dtype=float)
    origins = plan.positions(len(series))
    actual = np.array([series[origin : origin + plan.horizon] for origin in origins])
    scale = np.array([weekly_scale(series[origin - plan.window : origin]) for origin in origins])
    results = []
    for model in models:
        mean, deviation = np.empty_like(actual), np.empty_like(actual)
        learnt = None
        for turn, origin in enumerate(origins):
            # A copy of the past: no model can reach the values from the origin on.
            history = series[origin - plan.window : origin].copy()
            if turn % plan.refit == 0:
                learnt = model.fit(history)
            said = model.forecast(learnt, history, plan.horizon)
            mean[turn], deviation[turn] = said.mean, said.deviation
        results.append(Result(model.name, origins, actual, mean, deviation, scale))
    return results


def weekly_scale(history: np.ndarray) -> float:
    if len(history) <= WEEK:
        raise ValueError(f"the history has {len(history)} values, and needs more than {WEEK}")
    return mean_absolute_error(history[WEEK:], history[:-WEEK])
