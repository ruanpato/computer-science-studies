"""Monte Carlo estimates: a number that is an average, found by averaging random values.

The error of an average of n independent values with standard deviation sigma is sigma / sqrt(n), whatever the number is
and however many dimensions the points have. What can be improved is sigma.
"""

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np

Values = Callable[[int, np.random.Generator], np.ndarray]
Estimator = Callable[[int, int, np.random.Generator], np.ndarray]

E = math.e
RADIUS, BITES = 10.0, ((6.0, 8.0, 3.0), (-8.0, 6.0, 2.0))


@dataclass(frozen=True)
class Problem:
    """A number, and a random value whose average it is."""

    name: str
    about: str
    exact: float
    sigma: float  # the standard deviation of one value
    values: Values


def quarter_circle(count: int, rng: np.random.Generator) -> np.ndarray:
    """4 when a point of the unit square is within the quarter of a circle, and 0 when it is not."""
    x, y = rng.random(count), rng.random(count)
    return 4.0 * (x * x + y * y <= 1)


def lens(distance: float, one: float, other: float) -> float:
    """The area that two circles share."""
    a = one**2 * math.acos((distance**2 + one**2 - other**2) / (2 * distance * one))
    b = other**2 * math.acos((distance**2 + other**2 - one**2) / (2 * distance * other))
    sides = (one + other + distance, one + other - distance)
    sides += (one - other + distance, other - one + distance)
    return a + b - math.sqrt(math.prod(sides)) / 2


def pastel_left() -> float:
    """Half a circle of radius 10, without what two bites share with it. The bites do not touch each other."""
    bitten = sum(lens(math.hypot(x, y), RADIUS, r) for x, y, r in BITES)
    return math.pi * RADIUS**2 / 2 - bitten


def on_the_pastel(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    good = (x * x + y * y <= RADIUS**2) & (y >= 0)
    for left, up, radius in BITES:
        good &= (x - left) ** 2 + (y - up) ** 2 > radius**2
    return good


def pastel(count: int, rng: np.random.Generator) -> np.ndarray:
    """200 when a point of a tray of 20 by 10 falls on the pastel, and 0 when it does not."""
    x = 2 * RADIUS * rng.random(count) - RADIUS
    y = RADIUS * rng.random(count)
    return 2 * RADIUS**2 * on_the_pastel(x, y)


def share_spread(exact: float, box: float) -> float:
    """The standard deviation of a value that is `box` with probability exact / box, and 0 otherwise."""
    return math.sqrt(exact * (box - exact))


EXP_VARIANCE = (E * E - 1) / 2 - (E - 1) ** 2
PROBLEMS = {
    one.name: one
    for one in (
        Problem(
            "pi",
            "pi, from the darts that fall within a quarter of a circle",
            math.pi,
            share_spread(math.pi, 4),
            quarter_circle,
        ),
        Problem(
            "pastel",
            "the square centimetres left of a pastel after two bites of Sir Pounce",
            pastel_left(),
            share_spread(pastel_left(), 2 * RADIUS**2),
            pastel,
        ),
        Problem(
            "exp",
            "the integral of e^x from 0 to 1, which is e - 1",
            E - 1,
            math.sqrt(EXP_VARIANCE),
            lambda count, rng: np.exp(rng.random(count)),
        ),
    )
}


def problem(name: str) -> Problem:
    if name not in PROBLEMS:
        raise ValueError(f"there is no problem {name!r}; use {', '.join(PROBLEMS)}")
    return PROBLEMS[name]


def running(one: Problem, top: int, rng: np.random.Generator) -> np.ndarray:
    """The estimate after 1, 2, ..., top points."""
    return np.cumsum(one.values(top, rng)) / np.arange(1, top + 1)


@dataclass(frozen=True)
class Error:
    points: int
    measured: float  # the root of the average squared error of many runs
    expected: float


def errors(
    one: Problem, counts: Sequence[int], runs: int, rng: np.random.Generator
) -> list[Error]:
    """The error after each number of points, over many runs, beside sigma / sqrt(n)."""
    top = max(counts)
    squares = np.zeros(len(counts))
    for _ in range(runs):
        path = running(one, top, rng)
        squares += (path[np.array(counts) - 1] - one.exact) ** 2
    return [
        Error(n, math.sqrt(s / runs), one.sigma / math.sqrt(n))
        for n, s in zip(counts, squares.tolist(), strict=True)
    ]


# Four ways to spend n evaluations of e^x. Each one gives an estimate for each of `runs` runs.


def plain(points: int, runs: int, rng: np.random.Generator) -> np.ndarray:
    return np.exp(rng.random((runs, points))).mean(axis=1)


def antithetic(points: int, runs: int, rng: np.random.Generator) -> np.ndarray:
    """Each U goes with 1 - U. When one value is too large the other is too small."""
    u = rng.random((runs, points // 2))
    return (np.exp(u) + np.exp(1 - u)).mean(axis=1) / 2


CONTROL = 6 * (3 - E)  # cov(e^U, U) / var(U)


def control(points: int, runs: int, rng: np.random.Generator) -> np.ndarray:
    """U itself has a known mean. When its average came out too large, so did the one of e^U, by a known amount."""
    u = rng.random((runs, points))
    return (np.exp(u) - CONTROL * (u - 0.5)).mean(axis=1)


def stratified(points: int, runs: int, rng: np.random.Generator) -> np.ndarray:
    """One point in each of n equal pieces, so that they cannot crowd together."""
    u = (np.arange(points) + rng.random((runs, points))) / points
    return np.exp(u).mean(axis=1)


def stratified_variance(points: int) -> float:
    """The sum of the variances of e^x within each piece, over n^2.

    In a piece of width h around m, the variance is e^(2m) (sinh(h) / h - (2 sinh(h / 2) / h)^2). The two terms are nearly
    equal when h is small, so their difference is written as its series.
    """
    h = 1 / points
    middle = (np.arange(points) + 0.5) * h
    factor = h**2 / 12 + h**4 / 180 + h**6 / 6720
    return float(np.exp(2 * middle).sum()) * factor / points**2


PAIR_VARIANCE = (EXP_VARIANCE + E - (E - 1) ** 2) / 2
WAYS: dict[str, tuple[Estimator, Callable[[int], float]]] = {
    "plain": (plain, lambda n: EXP_VARIANCE / n),
    "antithetic": (antithetic, lambda n: PAIR_VARIANCE / (n // 2)),
    "control": (control, lambda n: (EXP_VARIANCE - CONTROL**2 / 12) / n),
    "stratified": (stratified, stratified_variance),
}


def race(
    points: int, runs: int, rng: np.random.Generator
) -> dict[str, tuple[float, float]]:
    """For each way, the measured error and the expected one."""
    if points < 2 or points % 2:
        raise ValueError(
            f"the points come in pairs, so use an even number, not {points}"
        )
    found = {}
    for name, (way, variance) in WAYS.items():
        answers = way(points, runs, rng)
        measured = math.sqrt(float(((answers - (E - 1)) ** 2).mean()))
        found[name] = (measured, math.sqrt(variance(points)))
    return found
