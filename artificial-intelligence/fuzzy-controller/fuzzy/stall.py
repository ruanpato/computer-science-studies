"""The stall on a sunny afternoon: what the fan does to the air, minute by minute.

The model is invented. The air of the stall exchanges heat and damp with the street, more when the fan is
faster, and gets both from the sun and from a pot of brigadeiro:

    dT/dt = heat(t) - k (T - T_street)        k = LEAK + DRAFT * fan / 100
    dH/dt = steam(t) - k (H - H_street)

Between two readings of the sensors the fan does not change, and the sources are taken at the middle of the
interval, so each step has the exact solution of a linear equation.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from fuzzy.inference import Grid

MINUTES = 240  # from 14:00 to 18:00
STEP = 0.5  # minutes between two readings
LEAK = 0.05  # per minute, through the open front
DRAFT = 0.25  # per minute, with the fan at full speed
SUN = 0.75  # degrees per minute at 14:00, through the canvas
POT = 0.45  # degrees per minute while a pot is on the stove
STEAM = 2.4  # points of humidity per minute, from the same pot
POTS = ((20, 50), (80, 120), (160, 200))  # when a pot is on the stove
STREET_HUMIDITY = 50.0

MELTS = 33.0  # degrees: the brigadeiros lose their shape
SOGGY = 70.0  # humidity: the sprinkles turn into paste
WINDY = 80.0  # fan speed: the paper cups leave

Control = Callable[[float, float], float]  # temperature, humidity -> fan


def street_temperature(minute: float) -> float:
    """From 28 degrees at 14:00 down to 24 at 18:00, in a straight line."""
    return 28 - 4 * minute / MINUTES


def cooking(minute: float) -> bool:
    return any(start <= minute < end for start, end in POTS)


def heat(minute: float) -> float:
    """The sun follows a quarter of a cosine, and is gone at 18:00."""
    sun = SUN * math.cos(math.pi / 2 * minute / MINUTES)
    return sun + (POT if cooking(minute) else 0)


def steam(minute: float) -> float:
    return STEAM if cooking(minute) else 0


@dataclass(frozen=True)
class Afternoon:
    """One value for each reading; `fan[i]` is the speed from reading i to the next one."""

    minutes: np.ndarray
    temperature: np.ndarray
    humidity: np.ndarray
    fan: np.ndarray

    def time(self, condition: np.ndarray) -> float:
        """Minutes for which a condition holds."""
        return float(condition.sum() * (self.minutes[1] - self.minutes[0]))

    @property
    def energy(self) -> float:
        """Mean power as a percentage of the full one: the power of a fan grows with the cube of its speed."""
        return float(((self.fan / 100) ** 3).mean() * 100)

    @property
    def travel(self) -> float:
        """How much the speed was changed, all changes added: from 0 to 100 and back is 200."""
        return float(np.abs(np.diff(self.fan)).sum())


def simulate(
    control: Control,
    temperature: float = 27.0,
    humidity: float = 50.0,
    minutes: float = MINUTES,
    step: float = STEP,
) -> Afternoon:
    """Runs a controller through the afternoon, from the conditions of the stall at 14:00."""
    rows = []
    for i in range(round(minutes / step)):
        now = i * step
        fan = min(max(control(temperature, humidity), 0.0), 100.0)
        rows.append((now, temperature, humidity, fan))
        middle = now + step / 2
        k = LEAK + DRAFT * fan / 100
        fade = math.exp(-k * step)
        settled = street_temperature(middle) + heat(middle) / k
        temperature = settled + (temperature - settled) * fade
        settled = STREET_HUMIDITY + steam(middle) / k
        humidity = min(settled + (humidity - settled) * fade, 100.0)
    return Afternoon(*map(np.array, zip(*rows, strict=True)))


def fuzzy_control(grid: Grid, method: str = "centroid") -> Control:
    def control(temperature: float, humidity: float) -> float:
        readings = {"temperature": np.array([temperature]), "humidity": np.array([humidity])}
        return float(grid.outputs(readings, method)[0])

    return control


def thermostat(on: float = 30.0, off: float = 28.0) -> Control:
    """Full speed from `on` degrees, nothing from `off`, and no change between the two."""
    running = False

    def control(temperature: float, humidity: float) -> float:
        nonlocal running
        running = temperature > off if running else temperature >= on
        return 100.0 if running else 0.0

    return control


def fixed(speed: float) -> Control:
    return lambda temperature, humidity: speed
