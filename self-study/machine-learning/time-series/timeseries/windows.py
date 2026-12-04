"""The window queries of sql/ beside the same calculations in pandas, from the same rows."""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd

from timeseries import database

ZONE = "America/Sao_Paulo"


def moving_averages(readings: pd.Series) -> pd.DataFrame:
    day, week = readings.rolling("24h"), readings.rolling("168h")
    return pd.DataFrame(
        {
            "megawatts": readings,
            "day_mean": day.mean(),
            "day_readings": day.count(),
            "week_mean": week.mean(),
            "mean_of_24_rows": readings.rolling(24, min_periods=1).mean(),
        }
    )


def daily_buckets(readings: pd.Series) -> pd.DataFrame:
    days = readings.tz_convert(ZONE).resample("D")
    frame = pd.DataFrame(
        {
            "mean_megawatts": days.mean(),
            "lowest_megawatts": days.min(),
            "highest_megawatts": days.max(),
            "readings": days.count(),
        }
    )
    # The query has no row for a day without readings, and resample does.
    return frame[frame["readings"] > 0].tz_convert("UTC")


def hourly_profile(readings: pd.Series) -> pd.DataFrame:
    wall = readings.index.tz_convert(ZONE)
    weekend = wall.day_of_week >= 5
    return pd.DataFrame(
        {
            "working_day": readings[~weekend].groupby(wall.hour[~weekend]).mean(),
            "weekend": readings[weekend].groupby(wall.hour[weekend]).mean(),
        }
    )


def gap_filling(readings: pd.Series) -> pd.DataFrame:
    hourly = readings.asfreq("h")
    return pd.DataFrame(
        {"megawatts": hourly, "carried": hourly.ffill(), "interpolated": hourly.interpolate("time")}
    )


def series(readings: pd.Series) -> pd.DataFrame:
    hourly = readings.asfreq("h")
    return pd.DataFrame(
        {"megawatts": hourly.fillna(hourly.shift(168)).fillna(hourly.ffill()), "filled": hourly.isna()}
    )


def week_over_week(readings: pd.Series) -> pd.DataFrame:
    hourly = readings.asfreq("h")
    before = hourly.shift(168)
    return pd.DataFrame(
        {"megawatts": hourly, "week_before": before, "change_percent": 100 * (hourly / before - 1)}
    )


def gaps(readings: pd.Series) -> pd.DataFrame:
    instants = readings.index.to_series()
    apart = (instants.diff() / pd.Timedelta(hours=1)).to_numpy()
    after = np.flatnonzero(apart > 1)
    hour = pd.Timedelta(hours=1)
    return pd.DataFrame(
        {
            "last_missing": readings.index[after] - hour,
            "hours": apart[after].astype(int) - 1,
        },
        index=readings.index[after - 1] + hour,
    )


@dataclass(frozen=True)
class Window:
    """A query, what it shows and the function that does the same in pandas."""

    file: str
    shows: str
    same: Callable[[pd.Series], pd.DataFrame]


WINDOWS = (
    Window("moving_averages.sql", "means of the last day and week", moving_averages),
    Window("daily_buckets.sql", "one row per day of the local clock", daily_buckets),
    Window("daily_load.sql", "the same days, from the continuous aggregate", daily_buckets),
    Window("hourly_profile.sql", "the mean of each local hour", hourly_profile),
    Window("gap_filling.sql", "every hour, with the gaps filled two ways", gap_filling),
    Window("series.sql", "every hour, filled only from the past", series),
    Window("week_over_week.sql", "each hour and the one a week before", week_over_week),
    Window("gaps.sql", "the runs of missing hours", gaps),
)


@dataclass(frozen=True)
class Comparison:
    window: Window
    rows: int
    gap: float
    """The largest difference between the two, over the largest value of its column; infinite when the rows or the
    missing values are not the same."""


def compare(connection, region: str) -> list[Comparison]:
    first, last = database.span(connection, region)
    readings = database.readings(connection, region)
    found = []
    for window in WINDOWS:
        left = database.query(connection, window.file, region=region, first=first, last=last)
        found.append(Comparison(window, len(left), difference(left, window.same(readings))))
    return found


def difference(left: pd.DataFrame, right: pd.DataFrame) -> float:
    if list(left.columns) != list(right.columns) or len(left) != len(right):
        return np.inf
    if not (plain(pd.Series(left.index)) == plain(pd.Series(right.index))).all():
        return np.inf
    largest = 0.0
    for column in left.columns:
        a, b = plain(left[column]), plain(right[column])
        if not (np.isnan(a) == np.isnan(b)).all():
            return np.inf
        known = ~np.isnan(a)
        if known.any():
            scale = float(np.abs(b[known]).max()) or 1.0
            largest = max(largest, float(np.abs(a[known] - b[known]).max()) / scale)
    return largest


def plain(column: pd.Series) -> np.ndarray:
    """The column as numbers; an instant becomes its seconds since 1970."""
    if isinstance(column.dtype, pd.DatetimeTZDtype) or (
        len(column) and isinstance(column.iloc[0], pd.Timestamp)
    ):
        instants = pd.DatetimeIndex(pd.to_datetime(column, utc=True))
        return ((instants - pd.Timestamp(0, tz="UTC")) / pd.Timedelta(seconds=1)).to_numpy(dtype=float)
    return column.to_numpy(dtype=float)
