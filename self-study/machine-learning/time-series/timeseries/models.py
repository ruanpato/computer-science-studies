"""The forecasting models, behind one interface: `fit` reads a history and returns what it learnt, and `forecast` uses
that on a history, the same or a later one, to say what comes next. Neither receives anything else."""

import warnings
from dataclasses import dataclass, replace
from typing import Protocol

import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

from timeseries import neighbours, smoothing  # noqa: F401  neighbours puts the next package on the path
from timeseries.forecast import Forecast

# isort: split
from regression import LinearModel, normal_equation

DAY, WEEK = 24, 168


class Model(Protocol):
    name: str

    def fit(self, history: np.ndarray) -> object: ...

    def forecast(self, learnt: object, history: np.ndarray, horizon: int) -> Forecast: ...


@dataclass(frozen=True)
class Naive:
    """The next values are the last one."""

    name: str = "naive"

    def fit(self, history: np.ndarray) -> float:
        return float(np.sqrt(np.mean(np.diff(history) ** 2)))

    def forecast(self, learnt: float, history: np.ndarray, horizon: int) -> Forecast:
        return Forecast(np.full(horizon, history[-1]), learnt * np.sqrt(np.arange(1, horizon + 1)))


@dataclass(frozen=True)
class SeasonalNaive:
    """The next values are those of the cycle before."""

    period: int = WEEK
    name: str = "seasonal naive"

    def fit(self, history: np.ndarray) -> float:
        return float(np.sqrt(np.mean((history[self.period :] - history[: -self.period]) ** 2)))

    def forecast(self, learnt: float, history: np.ndarray, horizon: int) -> Forecast:
        steps = np.arange(horizon)
        last = history[-self.period :]
        return Forecast(last[steps % self.period], learnt * np.sqrt(steps // self.period + 1.0))


@dataclass(frozen=True)
class OwnSmoothing:
    """Holt-Winters, from the recursions of smoothing.py."""

    period: int = WEEK
    name: str = "Holt-Winters (from scratch)"

    def fit(self, history: np.ndarray) -> smoothing.HoltWinters:
        return smoothing.fit(history, self.period)

    def forecast(self, learnt: smoothing.HoltWinters, history: np.ndarray, horizon: int) -> Forecast:
        level, slope, season = smoothing.starting_state(history, self.period)
        start = replace(learnt, level=level, slope=slope, season=season)
        end, _ = smoothing.smooth(history, start)
        return smoothing.forecast(end, horizon)


@dataclass(frozen=True)
class LibrarySmoothing:
    """Holt-Winters of statsmodels, from the same starting state and the same first guess, so that only the search for the
    weights differs: the library keeps alpha + gamma up to 1."""

    period: int = WEEK
    name: str = "Holt-Winters (statsmodels)"

    def _model(self, history: np.ndarray) -> ExponentialSmoothing:
        level, slope, season = smoothing.starting_state(history, self.period)
        return ExponentialSmoothing(
            history,
            trend="add",
            seasonal="add",
            seasonal_periods=self.period,
            initialization_method="known",
            initial_level=level,
            initial_trend=slope,
            initial_seasonal=np.array(season),
        )

    def fit(self, history: np.ndarray) -> tuple[float, float, float, float]:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            found = self._model(history).fit(start_params=np.array(smoothing.FIRST_GUESS))
        weights = found.params
        return (
            float(weights["smoothing_level"]),
            float(weights["smoothing_trend"]),
            float(weights["smoothing_seasonal"]),
            float(np.sqrt(np.mean(found.resid**2))),
        )

    def forecast(self, learnt: tuple[float, ...], history: np.ndarray, horizon: int) -> Forecast:
        alpha, beta, gamma, sigma = learnt
        done = self._model(history).fit(
            smoothing_level=alpha, smoothing_trend=beta, smoothing_seasonal=gamma, optimized=False
        )
        # The library simulates its intervals; those here come from the formula, with the weights that it found.
        shape = smoothing.HoltWinters(alpha, beta, gamma, 0.0, 0.0, (0.0,) * self.period)
        return Forecast(np.asarray(done.forecast(horizon)), sigma * smoothing.error_growth(shape, horizon))


@dataclass(frozen=True)
class SeasonalArima:
    """ARIMA (p, 0, q) (P, 0, Q) with a day as its season, on the changes from the same hour one week before.

    The weekly difference is taken here, and not by the library, whose state would otherwise carry 168 values more. Up
    to one week ahead the value of the week before is known, so it is added to the forecast, and the error is the same.
    """

    order: tuple[int, int, int] = (1, 0, 0)
    seasonal: tuple[int, int, int] = (1, 0, 0)
    name: str = "ARIMA (statsmodels)"

    def _model(self, history: np.ndarray) -> SARIMAX:
        change = history[WEEK:] - history[:-WEEK]
        return SARIMAX(change, order=self.order, seasonal_order=(*self.seasonal, DAY))

    def fit(self, history: np.ndarray) -> np.ndarray:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return np.asarray(self._model(history).fit(disp=False).params)

    def forecast(self, learnt: np.ndarray, history: np.ndarray, horizon: int) -> Forecast:
        if horizon > WEEK:
            raise ValueError(f"this model forecasts up to {WEEK} steps ahead, not {horizon}")
        change = self._model(history).filter(learnt).get_forecast(horizon)
        before = history[-WEEK : len(history) - WEEK + horizon]
        return Forecast(before + np.asarray(change.predicted_mean), np.asarray(change.se_mean))


@dataclass(frozen=True)
class LagRegression:
    """A line on past values, with the least squares of the linear regression work. Past the first step the forecasts
    take the place of the values that do not exist yet."""

    lags: tuple[int, ...] = (1, 2, 24, 25, 26, 168, 169, 170, 192, 193, 336, 337)
    name: str = "regression on lags"

    def table(self, history: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """One row per value that has all of its lags before it: the lags, and the value."""
        reach = max(self.lags)
        rows = np.arange(reach, len(history))
        return np.column_stack([history[rows - lag] for lag in self.lags]), history[rows]

    def fit(self, history: np.ndarray) -> tuple[LinearModel, float]:
        rows, values = self.table(history)
        if len(values) <= len(self.lags) + 1:
            raise ValueError(f"the history has {len(history)} values, too few for a lag of {max(self.lags)}")
        line = normal_equation(rows, values)
        errors = values - line.predict(rows)
        return line, float(np.sqrt(errors @ errors / (len(values) - len(self.lags) - 1)))

    def error_growth(self, line: LinearModel, horizon: int) -> np.ndarray:
        """An error enters the next values through the lags: `effect[j]` is what is left of it j steps later."""
        effect = np.zeros(horizon)
        effect[0] = 1.0
        for step in range(1, horizon):
            effect[step] = sum(
                weight * effect[step - lag]
                for weight, lag in zip(line.coef_, self.lags, strict=True)
                if lag <= step
            )
        return np.sqrt(np.cumsum(effect**2))

    def forecast(self, learnt: tuple[LinearModel, float], history: np.ndarray, horizon: int) -> Forecast:
        line, sigma = learnt
        known = np.concatenate([history, np.zeros(horizon)])
        for place in range(len(history), len(known)):
            known[place] = line.intercept_ + sum(
                weight * known[place - lag] for weight, lag in zip(line.coef_, self.lags, strict=True)
            )
        return Forecast(known[len(history) :], sigma * self.error_growth(line, horizon))


def candidates() -> list[Model]:
    """The orders and the lags that the command `choose` compares, on a stretch before the one that is reported."""
    orders = (
        ((1, 0, 0), (1, 0, 0)),
        ((1, 0, 1), (1, 0, 1)),
        ((2, 0, 0), (2, 0, 0)),
        ((2, 0, 1), (0, 0, 1)),
        ((2, 0, 1), (1, 0, 1)),
    )
    lags = (
        (1, 2, 24, 25, 168, 169),
        (1, 2, 3, 24, 25, 48, 168, 169, 336),
        (1, 2, 24, 25, 26, 168, 169, 170, 192, 193, 336, 337),
        (*range(1, 26), 48, 49, 168, 169, 170, 192, 193, 336, 337),
    )
    return [
        *(SeasonalArima(order, seasonal, f"ARIMA {order} {seasonal}") for order, seasonal in orders),
        *(
            LagRegression(
                some, "lags " + (" ".join(map(str, some)) if len(some) < 13 else "1 to 25, and 8 more")
            )
            for some in lags
        ),
    ]


def all_models() -> list[Model]:
    return [Naive(), SeasonalNaive(), OwnSmoothing(), LibrarySmoothing(), SeasonalArima(), LagRegression()]
