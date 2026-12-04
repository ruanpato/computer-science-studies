"""The two decompositions that the interface shows: the last weeks hour by hour, and the whole series day by day."""

import numpy as np
import pandas as pd

from timeseries.database import HourlySeries
from timeseries.decomposition import Decomposition, mstl
from timeseries.models import DAY, WEEK
from timeseries.windows import ZONE

YEAR = 365


def hourly_parts(series: HourlySeries, weeks: int, robust: bool = False) -> Decomposition:
    """A day and a week as cycles, over the last weeks."""
    if weeks < 2:
        raise ValueError(f"the decomposition needs 2 weeks or more, not {weeks}")
    return mstl(series.megawatts[-weeks * WEEK :], (DAY, WEEK), robust=robust)


def daily_means(series: HourlySeries) -> pd.Series:
    """The mean of each whole day of the local clock, from the series without gaps."""
    hourly = pd.Series(series.megawatts, index=series.instants.tz_convert(ZONE))
    days = hourly.resample("D")
    return days.mean()[days.count() >= DAY - 1]


def daily_parts(series: HourlySeries, robust: bool = False) -> tuple[pd.DatetimeIndex, Decomposition]:
    """A week and a year as cycles, over every day: it needs two years."""
    days = daily_means(series)
    return days.index, mstl(days.to_numpy(), (7, YEAR), robust=robust)


def yearly_growth(parts: Decomposition) -> float:
    """The slope of the line that is nearest to the trend, in units per year of 365.25 days."""
    days = np.arange(len(parts.trend))
    return float(np.polyfit(days, parts.trend, 1)[0] * 365.25)
