"""The invented problems of the studies, of the demo and of the tests, each with the answer in closed form."""

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

# A rubber duck of radius 1 and a quarter of the density of water floats with its bottom x below the surface,
# where the cap of water it displaces, pi x^2 (3 - x) / 3, is a quarter of the sphere, 4 pi / 3.
DUCK_FORMULA = "x**3 - 3*x**2 + 1"
DUCK_DEPTH = 1 - 2 * math.cos(math.radians(80))

# The points of the regression worked by hand in self-study/notes/linear-regression.md.
FOUR_POINTS = (np.array([0.0, 1.0, 2.0, 3.0]), np.array([1.0, 2.0, 2.0, 4.0]))


def duck(x):
    return x * x * x - 3 * x * x + 1


def duck_slope(x):
    return 3 * x * x - 6 * x


def touching(x):
    """(x - 1)^2 multiplied out: a root where the curve touches the axis without crossing it."""
    return x * x - 2 * x + 1


def touching_slope(x):
    return 2 * x - 2


def runge(x):
    """The function with which Runge showed that more equally spaced nodes can make a polynomial worse."""
    return 1 / (1 + 25 * x * x)


def stalls(n: int, cold: float, warm: float) -> tuple[np.ndarray, np.ndarray]:
    """n llamas in a row of stalls, each as warm as the mean of its neighbours, with the two ends given.

    The equations -x_(i-1) + 2 x_i - x_(i+1) = 0 have a straight line as their solution, and the spectral
    radius of Gauss-Seidel on them is cos^2(pi / (n + 1)).
    """
    matrix = 2 * np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1)
    side = np.zeros(n)
    side[0] += cold
    side[-1] += warm
    return matrix, side


def stalls_solution(n: int, cold: float, warm: float) -> np.ndarray:
    return np.linspace(cold, warm, n + 2)[1:-1]


def stalls_radius(n: int) -> float:
    return math.cos(math.pi / (n + 1)) ** 2


@dataclass(frozen=True)
class InitialValueProblem:
    name: str
    story: str
    formula: str
    f: Callable
    t0: float
    y0: object
    t1: float
    exact: Callable


# 1 in 20 capybaras knows the rumour at t = 0, and it spreads when one that knows meets one that does not.
RUMOUR = InitialValueProblem(
    "rumour",
    "a rumour among capybaras: each meeting of one that knows it and one that does not spreads it",
    "y' = 2 y (1 - y)",
    lambda _t, y: 2 * y * (1 - y),
    0.0,
    0.05,
    4.0,
    lambda t: 1 / (1 + 19 * np.exp(-2 * t)),
)

# A cuckoo on a spring: position and speed.
CUCKOO = InitialValueProblem(
    "cuckoo",
    "a cuckoo on a spring, with its position and its speed",
    "x' = v, v' = -x",
    lambda _t, y: np.array([y[1], -y[0]], dtype=y.dtype),
    0.0,
    (1.0, 0.0),
    2 * math.pi,
    lambda t: np.stack([np.cos(t), -np.sin(t)], axis=-1),
)

# A thermostat fifty times faster than the day it follows: the solution is slow and the problem is stiff.
THERMOSTAT_RATE = 50.0
THERMOSTAT = InitialValueProblem(
    "thermostat",
    "a nervous thermostat that corrects 50 times faster than the day changes",
    "y' = -50 (y - cos t) - sin t",
    lambda t, y: -THERMOSTAT_RATE * (y - np.cos(t)) - np.sin(t),
    0.0,
    1.0,
    2.0,
    np.cos,
)

INITIAL_VALUE_PROBLEMS = {p.name: p for p in (RUMOUR, CUCKOO, THERMOSTAT)}


def regression_system() -> tuple[np.ndarray, np.ndarray]:
    """H and g of the loss J(w, b) = 1/2 z^T H z - g^T z + constant of the four points, with z = (w, b)."""
    x, y = FOUR_POINTS
    columns = np.column_stack([x, np.ones_like(x)])
    return columns.T @ columns / len(x), columns.T @ y / len(x)
