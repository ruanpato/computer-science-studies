"""Initial value problems y' = f(t, y), y(t0) = y0: Euler, the fourth-order Runge-Kutta method and, with a step
that adapts to the error, the pair of Dormand and Prince.

y is a number or a vector, and the arithmetic has the precision of `dtype`.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from numerical_methods.errors import DivergedError, InvalidInputError, NotConvergedError

Slope = Callable[[float, np.ndarray], np.ndarray]


@dataclass(frozen=True)
class Trajectory:
    """The times and the states, one row of `y` per time; `rejected` counts the steps an adaptive run repeated."""

    t: np.ndarray
    y: np.ndarray
    evaluations: int
    rejected: int = 0

    @property
    def steps(self) -> int:
        return len(self.t) - 1


def euler_step(f: Slope, t: float, y: np.ndarray, h: float) -> np.ndarray:
    return y + h * f(t, y)


def rk4_step(f: Slope, t: float, y: np.ndarray, h: float) -> np.ndarray:
    k1 = f(t, y)
    k2 = f(t + h / 2, y + h / 2 * k1)
    k3 = f(t + h / 2, y + h / 2 * k2)
    k4 = f(t + h, y + h * k3)
    return y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)


# The tableau of Dormand and Prince (1980), RK5(4)7M: the fractions of the step, the weights of the earlier
# slopes in each stage (the last row is also the fifth-order solution), and the fourth-order weights.
DP_C = (0, 1 / 5, 3 / 10, 4 / 5, 8 / 9, 1, 1)
DP_A = (
    (),
    (1 / 5,),
    (3 / 40, 9 / 40),
    (44 / 45, -56 / 15, 32 / 9),
    (19372 / 6561, -25360 / 2187, 64448 / 6561, -212 / 729),
    (9017 / 3168, -355 / 33, 46732 / 5247, 49 / 176, -5103 / 18656),
    (35 / 384, 0, 500 / 1113, 125 / 192, -2187 / 6784, 11 / 84),
)
DP_B4 = (5179 / 57600, 0, 7571 / 16695, 393 / 640, -92097 / 339200, 187 / 2100, 1 / 40)


def dormand_prince_stages(
    f: Slope, t: float, y: np.ndarray, h: float
) -> tuple[np.ndarray, np.ndarray]:
    """The fifth-order step, and its difference from the fourth-order one, which estimates the error."""
    slopes: list[np.ndarray] = []
    point = y
    for c, row in zip(DP_C, DP_A, strict=True):
        point = y + h * sum(a * k for a, k in zip(row, slopes, strict=True))
        slopes.append(f(t + c * h, point))
    low = y + h * sum(b * k for b, k in zip(DP_B4, slopes, strict=True))
    return point, point - low


def dormand_prince_step(f: Slope, t: float, y: np.ndarray, h: float) -> np.ndarray:
    return dormand_prince_stages(f, t, y, h)[0]


STEPS = {
    "euler": (euler_step, 1),
    "rk4": (rk4_step, 4),
    "dormand-prince": (dormand_prince_step, 7),
}


def _start(t0: float, y0: object, t1: float, dtype: type) -> np.ndarray:
    y = np.array(y0, dtype=dtype)[()]
    if not (math.isfinite(t0) and math.isfinite(t1) and t0 < t1):
        raise InvalidInputError(
            f"The times must be finite, with the start before the end, not {t0} and {t1}."
        )
    if not np.all(np.isfinite(y)):
        raise InvalidInputError("The starting value must be finite.")
    return y


def solve_fixed(
    method: str,
    f: Slope,
    t0: float,
    y0: object,
    t1: float,
    steps: int,
    dtype: type = np.float64,
) -> Trajectory:
    """`steps` equal steps of "euler", "rk4" or "dormand-prince" from t0 to t1."""
    if method not in STEPS:
        raise InvalidInputError(
            f"The method must be one of {', '.join(STEPS)}, not {method!r}."
        )
    if steps < 1:
        raise InvalidInputError(f"The number of steps must be at least 1, not {steps}.")
    y = _start(t0, y0, t1, dtype)
    move, cost = STEPS[method]
    h = (t1 - t0) / steps
    times = t0 + h * np.arange(steps + 1)
    states = np.empty((steps + 1, *np.shape(y)), dtype=dtype)
    states[0] = y
    with np.errstate(all="ignore"):
        for k in range(steps):
            y = move(f, dtype(times[k]), y, dtype(h))
            if not np.all(np.isfinite(y)):
                raise DivergedError(
                    f"The solution grew past the largest number by t = {times[k + 1]:.4g}, with steps of {h:.4g}. "
                    "The step is too long for this problem, or its solution has no bound: take more steps.",
                    Trajectory(times[: k + 1], states[: k + 1], cost * (k + 1)),
                )
            states[k + 1] = y
    return Trajectory(times, states, cost * steps)


def euler(
    f: Slope, t0: float, y0: object, t1: float, steps: int, dtype: type = np.float64
) -> Trajectory:
    """y_(k+1) = y_k + h f(t_k, y_k)."""
    return solve_fixed("euler", f, t0, y0, t1, steps, dtype)


def rk4(
    f: Slope, t0: float, y0: object, t1: float, steps: int, dtype: type = np.float64
) -> Trajectory:
    """A weighted mean of four slopes: one at the start, two in the middle, one at the end."""
    return solve_fixed("rk4", f, t0, y0, t1, steps, dtype)


def adaptive(
    f: Slope,
    t0: float,
    y0: object,
    t1: float,
    rtol: float = 1e-6,
    atol: float = 1e-9,
    max_steps: int = 100_000,
) -> Trajectory:
    """Dormand-Prince with steps as long as the tolerance allows.

    A step is accepted when its estimated error, divided by atol + rtol |y|, has a root mean square of at most
    1. Either way the next step is the one that would have reached 0.9 of that bound, since the estimate
    shrinks with the fifth power of h, and at most 5 times longer or shorter.
    """
    if not (rtol > 0 and atol > 0) or max_steps < 1:
        raise InvalidInputError(
            "The tolerances and the limit of steps must be above 0."
        )
    y = _start(t0, y0, t1, np.float64)
    t, h = t0, (t1 - t0) / 100
    times, states = [t0], [y]
    evaluations = rejected = 0
    with np.errstate(all="ignore"):
        while t < t1:
            if len(times) + rejected > max_steps:
                raise NotConvergedError(
                    f"The adaptive method used its {max_steps} steps and is at t = {t:.4g}. Loosen the tolerance; "
                    "if that does not help, the problem is stiff and calls for an implicit method.",
                    Trajectory(
                        np.array(times), np.array(states), evaluations, rejected
                    ),
                )
            h = min(h, t1 - t)
            if t + h == t:
                raise DivergedError(
                    f"The step shrank below the precision of t at t = {t:.6g}: the solution has no bound there, or "
                    "the tolerance is too tight.",
                    Trajectory(
                        np.array(times), np.array(states), evaluations, rejected
                    ),
                )
            new, error = dormand_prince_stages(f, t, y, h)
            evaluations += 7
            scale = atol + rtol * np.maximum(np.abs(y), np.abs(new))
            size = float(np.sqrt(np.mean((error / scale) ** 2)))
            if not math.isfinite(size):
                size = 1e10
            if size <= 1:
                t = t1 if h == t1 - t else t + h
                y = new
                times.append(t)
                states.append(y)
            else:
                rejected += 1
            h *= min(5.0, max(0.2, 0.9 * max(size, 1e-10) ** -0.2))
    return Trajectory(np.array(times), np.array(states), evaluations, rejected)


def amplification(method: str, z: float) -> float:
    """What one step multiplies y by, for y' = lambda y and z = h lambda."""
    move, _ = STEPS[method]
    return float(move(lambda _t, y: z * y, 0.0, 1.0, 1.0))
