"""The exact side of every comparison: a one-dimensional density on a fine grid."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Marginal:
    """The posterior of one quantity, without any draw."""

    mean: float
    sd: float
    grid: np.ndarray
    density: np.ndarray
    cumulative: np.ndarray

    def quantile(self, q: float) -> float:
        return float(np.interp(q, self.cumulative, self.grid))

    def interval(self, level: float = 0.95) -> tuple[float, float]:
        tail = (1 - level) / 2
        return self.quantile(tail), self.quantile(1 - tail)


def marginal(grid: np.ndarray, log_density: np.ndarray) -> Marginal:
    """Divide a density by its integral and integrate the rest, with the trapezoid rule between the points.

    The grid has to reach where the density is negligible on both sides; then the rule is very precise for a smooth
    density, because the errors of the trapezoids cancel.
    """
    density = np.exp(log_density - log_density.max())
    steps = np.diff(grid)
    area = np.concatenate([[0], ((density[1:] + density[:-1]) / 2 * steps).cumsum()])
    density = density / area[-1]
    mean = float(np.trapezoid(grid * density, grid))
    variance = float(np.trapezoid((grid - mean) ** 2 * density, grid))
    return Marginal(mean, variance**0.5, grid, density, area / area[-1])
