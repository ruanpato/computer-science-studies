"""Bisection, Newton's method and the secant method for f(x) = 0 with one unknown.

The code only adds, subtracts, multiplies, divides and compares, so the same functions run on floats and on
decimal.Decimal, whose hundreds of digits show an order of convergence that a double is too short to show.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from numerical_methods.errors import (
    CycleError,
    DivergedError,
    InvalidInputError,
    NoSignChangeError,
    NotARootError,
    NotConvergedError,
    UndefinedValueError,
    ZeroDerivativeError,
)

Real = Any  # float, numpy.floating or decimal.Decimal
Function = Callable[[Real], Real]

FAR = (
    10**50
)  # an iterate this many times farther than the start is on its way to infinity


@dataclass(frozen=True)
class Step:
    """One iteration: the point, the value of f there, and how far the method moved to reach it.

    For bisection, `change` is half the width of the interval, which is also a bound of the error.
    """

    x: Real
    value: Real
    change: Real


@dataclass(frozen=True)
class Root:
    method: str
    root: Real
    residual: Real
    steps: tuple[Step, ...]

    @property
    def iterations(self) -> int:
        return len(self.steps)


def value_at(f: Function, x: Real) -> Real:
    """f(x), or an UndefinedValueError when f cannot be computed there or the result is not finite."""
    try:
        value = f(x)
        finite = math.isfinite(value)
    except (ArithmeticError, ValueError, TypeError) as error:
        raise UndefinedValueError(
            f"The function cannot be computed at x = {float(x):.6g} ({type(error).__name__})."
        ) from error
    if not finite:
        raise UndefinedValueError(
            f"The function has no finite value at x = {float(x):.6g}."
        )
    return value


def _check(tol: Real, max_iterations: int, *points: Real) -> None:
    if not tol > 0:
        raise InvalidInputError(f"The tolerance must be above 0, not {tol}.")
    if max_iterations < 1:
        raise InvalidInputError("The limit of iterations must be at least 1.")
    for point in points:
        if not math.isfinite(point):
            raise InvalidInputError(f"A starting point must be finite, not {point}.")


def bisection(
    f: Function, a: Real, b: Real, tol: Real = 1e-12, max_iterations: int = 200
) -> Root:
    """A root of f in [a, b], whose ends must give f opposite signs, with an error of at most `tol`.

    Each iteration looks at the midpoint and keeps the half where the sign changes. It also stops when the
    midpoint rounds to one of the ends: there is no floating-point number left between them.
    """
    _check(tol, max_iterations, a, b)
    if not a < b:
        raise InvalidInputError(
            f"The interval must have a < b, not a = {a} and b = {b}."
        )
    low, high = value_at(f, a), value_at(f, b)
    for end, value in ((a, low), (b, high)):
        if value == 0:
            return Root("bisection", end, value, ())
    if (low > 0) == (high > 0):
        raise NoSignChangeError(
            f"f({float(a):g}) = {float(low):.6g} and f({float(b):g}) = {float(high):.6g} have the same sign. "
            "Bisection needs an interval where f changes sign; plot f, or try another one."
        )
    largest = max(abs(low), abs(high))
    steps: list[Step] = []
    while len(steps) < max_iterations:
        half = (b - a) / 2
        middle = a + half
        value = value_at(f, middle)
        steps.append(Step(middle, value, half))
        if value == 0 or half <= tol or middle in (a, b):
            if len(steps) > 10 and abs(value) >= largest:
                raise NotARootError(
                    f"f changes sign at x = {float(middle):.6g} without crossing zero: the value there is "
                    f"{float(value):.3g}. It is a pole or a jump, not a root."
                )
            return Root("bisection", middle, value, tuple(steps))
        if (value > 0) == (low > 0):
            a = middle
        else:
            b = middle
    raise NotConvergedError(
        f"Bisection did not reach the tolerance {tol} in {max_iterations} iterations. "
        "Allow more: each one halves the interval.",
        Root("bisection", middle, value, tuple(steps)),
    )


def _iterate(
    method: str,
    move: Callable[[Real, Real], Real],
    f: Function,
    x: Real,
    tol: Real,
    max_iterations: int,
) -> Root:
    """The loop Newton and the secant method share; `move` gives the change of x from x and f(x)."""
    value = value_at(f, x)
    name = {"newton": "Newton's method", "secant": "The secant method"}[method]
    far = FAR * max(1, abs(x))
    steps: list[Step] = []
    visited = {x: 0}
    while value != 0:
        if len(steps) == max_iterations:
            raise NotConvergedError(
                f"{name} did not settle in {max_iterations} iterations; the last point was "
                f"{float(x):.6g}. Start closer to the root, or use bisection.",
                Root(method, x, value, tuple(steps)),
            )
        change = move(x, value)
        target = x + change
        partial = Root(method, x, value, tuple(steps))
        if not math.isfinite(target) or abs(target) > far:
            raise DivergedError(
                f"{name} diverged: after {len(steps)} iterations it left {float(x):.3g} for "
                "infinity. Start closer to the root, or use bisection.",
                partial,
            )
        x = target
        try:
            value = value_at(f, x)
        except UndefinedValueError as error:
            raise DivergedError(
                f"{name} left the points where f can be computed: {error}",
                partial,
            ) from error
        steps.append(Step(x, value, abs(change)))
        if abs(change) <= tol * max(1, abs(x)):
            break
        if method == "newton" and x in visited:
            period = len(steps) - visited[x]
            raise CycleError(
                f"Newton came back to x = {float(x):.6g} after {period} iterations: it is in a cycle and will "
                "never converge. Start somewhere else, or use bisection.",
                Root(method, x, value, tuple(steps)),
            )
        visited[x] = len(steps)
    return Root(method, x, value, tuple(steps))


def newton(
    f: Function,
    derivative: Function,
    x0: Real,
    tol: Real = 1e-12,
    max_iterations: int = 50,
) -> Root:
    """A root of f by x <- x - f(x) / f'(x), until a step is at most tol * max(1, |x|)."""
    _check(tol, max_iterations, x0)

    def move(x: Real, value: Real) -> Real:
        slope = value_at(derivative, x)
        if slope == 0:
            raise ZeroDerivativeError(
                f"The derivative is 0 at x = {float(x):.6g}: the tangent is horizontal and never meets the axis. "
                "Start somewhere else, or use bisection."
            )
        return -value / slope

    return _iterate("newton", move, f, x0, tol, max_iterations)


def secant(
    f: Function, x0: Real, x1: Real, tol: Real = 1e-12, max_iterations: int = 100
) -> Root:
    """A root of f by Newton's step with the slope of the line through the last two points."""
    _check(tol, max_iterations, x0, x1)
    if x0 == x1:
        raise InvalidInputError("The secant method needs two different points.")
    previous = [x0, value_at(f, x0)]

    def move(x: Real, value: Real) -> Real:
        if value == previous[1]:
            raise ZeroDerivativeError(
                f"f has the same value at x = {float(previous[0]):.6g} and x = {float(x):.6g}: the secant is "
                "horizontal and never meets the axis. Choose other points."
            )
        change = -value * (x - previous[0]) / (value - previous[1])
        previous[:] = [x, value]
        return change

    return _iterate("secant", move, f, x1, tol, max_iterations)
