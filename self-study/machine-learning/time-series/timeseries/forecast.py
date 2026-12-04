"""What a model says of the future, and how far it was from what happened."""

from dataclasses import dataclass

import numpy as np
from scipy.stats import norm


@dataclass(frozen=True)
class Forecast:
    """The mean and the standard deviation of each step ahead; the interval assumes that the errors are normal."""

    mean: np.ndarray
    deviation: np.ndarray

    def interval(self, level: float) -> tuple[np.ndarray, np.ndarray]:
        if not 0 < level < 1:
            raise ValueError(f"the level of an interval is between 0 and 1, not {level}")
        reach = norm.ppf(0.5 + level / 2) * self.deviation
        return self.mean - reach, self.mean + reach


def mean_absolute_error(actual: np.ndarray, forecast: np.ndarray) -> float:
    return float(np.mean(np.abs(actual - forecast)))


def root_mean_squared_error(actual: np.ndarray, forecast: np.ndarray) -> float:
    return float(np.sqrt(np.mean((actual - forecast) ** 2)))
