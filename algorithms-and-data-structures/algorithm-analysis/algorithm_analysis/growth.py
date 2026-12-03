"""Which growth fits a series of measurements best: one constant times each candidate, compared in the logarithm."""

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from algorithm_analysis.errors import AnalysisError

CANDIDATES: dict[str, Callable[[float], float]] = {
    "1": lambda n: 1.0,
    "lg n": math.log2,
    "n": float,
    "n lg n": lambda n: n * math.log2(n),
    "n lg^2 n": lambda n: n * math.log2(n) ** 2,
    "n^1.5": lambda n: n**1.5,
    "n^2": lambda n: n**2,
    "n^2 lg n": lambda n: n**2 * math.log2(n),
    "n^3": lambda n: n**3,
}


@dataclass(frozen=True)
class Fit:
    """y = constant * g(n). `spread` is the typical factor, less 1, between the curve and a point: 0.05 is 5%."""

    growth: str
    constant: float
    spread: float


def fits(points: Sequence[tuple[float, float]]) -> list[Fit]:
    """Every candidate, the best one first.

    With ln y = ln c + ln g(n), the best ln c is the average of ln(y / g(n)), and what is left is the distance to it.
    A factor counts the same at 256 items and at a million, where the squares of y - c g(n) would see only the last
    points."""
    if len(points) < 3:
        raise AnalysisError("A fit needs at least three sizes.")
    if any(n < 2 or y <= 0 for n, y in points):
        raise AnalysisError("A fit needs sizes from 2 on and measures above 0.")
    found = []
    for name, growth in CANDIDATES.items():
        logs = [math.log(y / growth(n)) for n, y in points]
        centre = math.fsum(logs) / len(logs)
        variance = math.fsum((log - centre) ** 2 for log in logs) / len(logs)
        found.append(Fit(name, math.exp(centre), math.expm1(math.sqrt(variance))))
    return sorted(found, key=lambda fit: fit.spread)
