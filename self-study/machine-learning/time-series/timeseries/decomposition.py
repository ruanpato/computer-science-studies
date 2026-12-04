"""Trend, seasonality and remainder: the classical decomposition, STL with its local regression, and STL repeated for
several periods. Each one is additive: y = trend + seasonal + remainder."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Decomposition:
    """The parts of a series. `seasonal` has one row per period; the classical trend is NaN at both ends."""

    observed: np.ndarray
    trend: np.ndarray
    seasonal: np.ndarray
    periods: tuple[int, ...]

    @property
    def remainder(self) -> np.ndarray:
        return self.observed - self.trend - self.seasonal.sum(axis=0)

    def strength(self, row: int) -> float:
        """How much of the variance left without the trend and the other cycles is this cycle, from 0 to 1."""
        remainder = self.remainder
        known = np.isfinite(remainder)
        with_cycle = np.var((self.seasonal[row] + remainder)[known])
        return max(0.0, 1.0 - float(np.var(remainder[known]) / with_cycle)) if with_cycle > 0 else 0.0


def checked(y: np.ndarray, period: int) -> np.ndarray:
    y = np.asarray(y, dtype=float)
    if y.ndim != 1:
        raise ValueError("the series must be one array of numbers")
    if not np.isfinite(y).all():
        raise ValueError("the series has missing values: fill its gaps first")
    if period < 2:
        raise ValueError(f"the period must be 2 or more, not {period}")
    if len(y) < 2 * period:
        raise ValueError(
            f"a period of {period} needs {2 * period} values at least, and the series has {len(y)}"
        )
    return y


def moving_mean(y: np.ndarray, window: int) -> np.ndarray:
    """The mean of each run of `window` values: len(y) - window + 1 of them."""
    return np.convolve(y, np.full(window, 1.0 / window), mode="valid")


def classical(y: np.ndarray, period: int) -> Decomposition:
    """The trend is a centred moving average as long as the period, so that each season weighs the same; the seasonal
    part is the mean of what is left at each season, moved to add up to zero.

    The window of an even period has period + 1 values, the first and the last with half the weight.
    """
    y = checked(y, period)
    weights = np.full(period, 1.0) if period % 2 else np.concatenate([[0.5], np.ones(period - 1), [0.5]])
    half = len(weights) // 2
    trend = np.full(len(y), np.nan)
    trend[half : len(y) - half] = np.convolve(y, weights / period, mode="valid")
    detrended = y - trend
    figure = np.array([np.nanmean(detrended[season::period]) for season in range(period)])
    figure -= figure.mean()
    seasonal = np.tile(figure, len(y) // period + 1)[: len(y)]
    return Decomposition(y, trend, seasonal[None, :], (period,))


def loess(
    y: np.ndarray, span: int, robustness: np.ndarray | None = None, at: np.ndarray | None = None
) -> np.ndarray:
    """Local regression: at each position, a line fitted to the `span` nearest values, the near ones weighing more.

    The values stand at positions 0, 1, 2...; `at` gives other positions to evaluate, by default those. The weight of a
    value at distance d is (1 - (d/h)^3)^3, with h the distance of the farthest of them. When the series is shorter than
    the span, h grows as if the missing values were there. `robustness` multiplies the weights.
    """
    n = len(y)
    places = np.arange(n, dtype=float) if at is None else np.asarray(at, dtype=float)
    width = min(span, n)
    first = np.clip(np.floor(places).astype(int) - span // 2, 0, n - width)
    index = first[:, None] + np.arange(width)
    distance = np.abs(index - places[:, None])
    reach = distance.max(axis=1, keepdims=True) + max(0, (span - n) // 2)
    with np.errstate(divide="ignore", invalid="ignore"):
        weight = np.where(reach > 0, (1.0 - (distance / reach) ** 3) ** 3, 1.0)
    weight[distance <= 0.001 * reach] = 1.0
    weight[distance > 0.999 * reach] = 0.0
    if robustness is not None:
        weight *= robustness[index]
    total = weight.sum(axis=1, keepdims=True)
    known = total[:, 0] > 0
    weight = np.divide(weight, total, out=np.zeros_like(weight), where=total > 0)
    centre = (weight * index).sum(axis=1, keepdims=True)
    spread = (weight * (index - centre) ** 2).sum(axis=1, keepdims=True)
    # A line only where the weighted positions are apart: elsewhere the mean is all that they tell.
    slanted = np.sqrt(spread) > 0.001 * (n - 1)
    tilt = np.divide(places[:, None] - centre, spread, out=np.zeros_like(spread), where=slanted)
    weight *= 1.0 + tilt * (index - centre)
    smooth = (weight * y[index]).sum(axis=1)
    # Robustness can leave a window without weight: the value itself stays.
    return np.where(known, smooth, y[np.clip(np.round(places).astype(int), 0, n - 1)])


def odd_from(value: float) -> int:
    """The smallest odd whole number that is not below the value."""
    whole = int(np.ceil(value))
    return whole if whole % 2 else whole + 1


def bisquare(remainder: np.ndarray) -> np.ndarray:
    """The weight of each value from the size of its remainder: 1 near zero, 0 from six medians on."""
    size = np.abs(remainder)
    limit = 6.0 * np.median(size)
    if limit == 0:
        return np.ones_like(size)
    weight = (1.0 - (size / limit) ** 2) ** 2
    weight[size <= 0.001 * limit] = 1.0
    weight[size > 0.999 * limit] = 0.0
    return weight


def stl(y: np.ndarray, period: int, seasonal_span: int = 7, robust: bool = False) -> Decomposition:
    """STL, the seasonal and trend decomposition by local regression, with lines and the spans that statsmodels chooses.

    Each round smooths, season by season, the series without the trend; takes out what is slow in the result, so that
    the trend stays in one place only; and smooths the series without the seasonal part to get the next trend. With
    `robust`, outer rounds give less weight to the values that the parts do not explain.
    """
    y = checked(y, period)
    if seasonal_span < 7 or seasonal_span % 2 == 0:
        raise ValueError(f"the seasonal span must be an odd number from 7 on, not {seasonal_span}")
    n = len(y)
    low_span = odd_from(period + 1)
    trend_span = odd_from(1.5 * period / (1.0 - 1.5 / seasonal_span))
    inner, outer = (2, 15) if robust else (5, 0)
    trend, seasonal = np.zeros(n), np.zeros(n)
    weights = None
    for turn in range(outer + 1):
        for _ in range(inner):
            detrended = y - trend
            # Each season, smoothed over the cycles and extended by one cycle on each side.
            cycles = np.empty(n + 2 * period)
            for season in range(period):
                values = detrended[season::period]
                own = None if weights is None else weights[season::period]
                places = np.arange(-1, len(values) + 1)
                cycles[season::period] = loess(values, seasonal_span, own, places)
            slow = moving_mean(moving_mean(moving_mean(cycles, period), period), 3)
            seasonal = cycles[period : period + n] - loess(slow, low_span)
            trend = loess(y - seasonal, trend_span, weights)
        if turn < outer:
            weights = bisquare(y - trend - seasonal)
    return Decomposition(y, trend, seasonal[None, :], (period,))


def mstl(y: np.ndarray, periods: tuple[int, ...], rounds: int = 2, robust: bool = False) -> Decomposition:
    """Several cycles in one series: STL for each period, from the shortest on, over the series without the other cycles.

    The seasonal spans are 11, 15, 19..., so that a longer cycle, seen fewer times, changes more slowly.
    """
    periods = tuple(sorted(periods))
    y = checked(y, periods[-1])
    cycles = np.zeros((len(periods), len(y)))
    trend = np.zeros(len(y))
    for _ in range(rounds):
        for row, period in enumerate(periods):
            others = cycles.sum(axis=0) - cycles[row]
            part = stl(y - others, period, 11 + 4 * row, robust)
            cycles[row], trend = part.seasonal[0], part.trend
    return Decomposition(y, trend, cycles, periods)
