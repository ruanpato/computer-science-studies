"""The invented series: two years of the electricity of two villages, with a trend, cycles and gaps that are known."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np

ZONE = ZoneInfo("America/Sao_Paulo")
START = datetime(2017, 7, 1, tzinfo=ZONE).astimezone(UTC)
HOURS = 2 * 365 * 24


@dataclass(frozen=True)
class Village:
    """The load is level + trend + year + week + day + noise, in megawatts, and the day follows the clock on the wall."""

    code: str
    name: str
    level: float
    growth: float
    summer: float
    weekend: float
    evening: float
    noise: float
    seed: int


VILLAGES = (
    # The baker lights the ovens at four, and at nine in the evening everybody watches the same soap opera.
    Village("VS", "Vila Sossego", 620.0, 18.0, 45.0, -70.0, 160.0, 7.0, 158),
    # Smaller, and with a disco that opens on Saturdays only.
    Village("BP", "Brejo do Pinguim", 240.0, -6.0, -20.0, 25.0, 60.0, 4.0, 851),
)

# Hours without a reading, from the start: where the gap begins and how long it is.
GAPS = {
    "VS": ((1500, 5), (4000, 1), (9003, 30), (14210, 2)),  # the 30 hours: a goat ate the cable of the meter
    "BP": ((777, 3), (12000, 12)),
}


@dataclass(frozen=True)
class Truth:
    """The parts that made a series, hour by hour; their sum is the load without gaps."""

    instants: list[datetime]
    trend: np.ndarray
    year: np.ndarray
    week: np.ndarray
    day: np.ndarray
    noise: np.ndarray

    @property
    def load(self) -> np.ndarray:
        return self.trend + self.year + self.week + self.day + self.noise


def truth(village: Village, hours: int = HOURS) -> Truth:
    instants = [START + timedelta(hours=hour) for hour in range(hours)]
    walls = [instant.astimezone(ZONE) for instant in instants]
    clock = np.array([wall.hour for wall in walls], dtype=float)
    weekday = np.array([wall.weekday() for wall in walls])
    years = np.arange(hours) / (365.25 * 24)
    trend = village.level + village.growth * years
    # The middle of January is the peak of the summer, half a year after the start.
    year = village.summer * np.cos(2 * np.pi * (years - 0.54))
    week = np.where(weekday >= 5, village.weekend, 0.0)
    week -= village.weekend * 2 / 7
    profile = daily_profile(village.evening)
    day = profile[clock.astype(int)]
    rng = np.random.default_rng(village.seed)
    shocks = rng.normal(0.0, village.noise, hours)
    noise = np.empty(hours)
    left = 0.0
    for hour, shock in enumerate(shocks.tolist()):
        left = 0.7 * left + shock
        noise[hour] = left
    return Truth(instants, trend, year, week, day, noise)


def daily_profile(evening: float) -> np.ndarray:
    """The 24 hours of a day around zero: low at night, the ovens at four, the offices, and the peak at nine."""
    hours = np.arange(24)

    def bump(middle: float, width: float) -> np.ndarray:
        away = np.minimum(np.abs(hours - middle), 24 - np.abs(hours - middle))
        return np.exp(-0.5 * (away / width) ** 2)

    profile = evening * (0.35 * bump(4, 0.8) + 0.8 * bump(14, 3.5) + bump(20.5, 1.5))
    return profile - profile.mean()


def readings(village: Village, hours: int = HOURS) -> list[tuple[str, datetime, float]]:
    """What the meter wrote: (village, instant in UTC, megawatts), without the hours of the gaps."""
    parts = truth(village, hours)
    missing = {first + more for first, length in GAPS[village.code] for more in range(length)}
    return [
        (village.code, instant, round(float(load), 3))
        for hour, (instant, load) in enumerate(zip(parts.instants, parts.load, strict=True))
        if hour not in missing
    ]
