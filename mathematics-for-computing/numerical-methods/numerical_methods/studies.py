"""The measurements behind the table of orders and the charts: each function returns numbers, and draws nothing."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal, localcontext
from functools import cache

import numpy as np
from linear_algebra import solve

from numerical_methods import interpolation, problems
from numerical_methods.errors import DivergedError, NotConvergedError
from numerical_methods.linear_systems import (
    gauss_seidel,
    iteration_matrix,
    observed_rate,
    spectral_radius,
)
from numerical_methods.ode import STEPS, adaptive, amplification, solve_fixed
from numerical_methods.orders import (
    iteration_orders,
    iteration_rate,
    step_order,
    turning_point,
)
from numerical_methods.quadrature import simpson, trapezoid
from numerical_methods.roots import Root, bisection, newton, secant

GOLDEN = (1 + 5**0.5) / 2
EPS = float(np.finfo(np.float64).eps)
DIGITS = 600


@dataclass(frozen=True)
class Curve:
    """An error against a count (iterations, nodes, panels or steps), and the order in 1 / count, if it has one."""

    name: str
    counts: tuple[int, ...]
    errors: tuple[float, ...]
    order: float | None = None

    @property
    def turning(self) -> tuple[int, float] | None:
        """The count from which rounding is larger than the error of the method, with the error there, or None
        when the curve ends before it."""
        k = turning_point(self.errors, self.order)
        return None if k is None else (self.counts[k], self.errors[k])


# --- roots ---------------------------------------------------------------------------------------------------


def root_curves() -> list[Curve]:
    """The error after each iteration, in doubles, for the depth of the duck and for a root that only touches."""
    duck, slope = problems.duck, problems.duck_slope
    runs: list[tuple[str, Root, float, float]] = [
        (
            "bisection",
            bisection(duck, 0.0, 1.0, tol=1e-15),
            0.5,
            problems.DUCK_DEPTH,
        ),
        ("secant", secant(duck, 0.0, 1.0), 1.0, problems.DUCK_DEPTH),
        ("newton", newton(duck, slope, 1.0), 1.0, problems.DUCK_DEPTH),
        (
            "newton, double root",
            newton(problems.touching, problems.touching_slope, 1.9),
            1.9,
            1.0,
        ),
    ]
    curves = []
    for name, run, start, root in runs:
        points = [step.x for step in run.steps]
        if name != "bisection":
            points = [start, *points]
        first = 1 if name == "bisection" else 0
        errors = tuple(abs(float(x) - root) for x in points)
        curves.append(Curve(name, tuple(range(first, first + len(errors))), errors))
    return curves


@cache
def root_orders() -> dict[str, float]:
    """The last measured order of Newton and of the secant method with 600 digits, where rounding is far away."""
    with localcontext() as context:
        context.prec = DIGITS
        one, tol = Decimal(1), Decimal(10) ** -(DIGITS // 3)
        duck, slope = problems.duck, problems.duck_slope
        root = newton(duck, slope, one, tol=Decimal(10) ** -(DIGITS - 5)).root
        runs = {
            "newton": newton(duck, slope, one, tol=tol),
            "secant": secant(duck, Decimal(0), one, tol=tol),
        }
        return {
            name: iteration_orders(
                [e for step in run.steps if (e := abs(step.x - root)) != 0]
            )[-1]
            for name, run in runs.items()
        }


# --- Gauss-Seidel --------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class SweepStudy:
    n: int
    curve: Curve
    rate: float
    radius: float
    computed_radius: float
    direct_error: float


def sweep_study(n: int, cold: float = 10.0, warm: float = 38.0) -> SweepStudy:
    """Gauss-Seidel on the row of llamas: the relative error per sweep, its rate, and the error of LU.

    The sweeps go on past the point where they still help, so that the curve shows where rounding stops them.
    """
    matrix, side = problems.stalls(n, cold, warm)
    exact = problems.stalls_solution(n, cold, warm)
    sweeps = round(1.3 * np.log(EPS) / np.log(problems.stalls_radius(n)))
    try:
        run = gauss_seidel(matrix, side, tol=1e-30, max_sweeps=sweeps)
    except NotConvergedError as error:
        run = error.result
    errors = tuple(float(np.max(np.abs(x - exact))) / warm for x in run.history)
    return SweepStudy(
        n,
        Curve(f"{n} stalls", tuple(range(len(errors))), errors),
        observed_rate(run.history, exact),
        problems.stalls_radius(n),
        spectral_radius(iteration_matrix(matrix)),
        float(np.max(np.abs(solve(matrix, side) - exact))) / warm,
    )


# --- interpolation -------------------------------------------------------------------------------------------

NODE_COUNTS = tuple(range(2, 61, 2))
GRID = np.linspace(-1, 1, 2001)


def interpolation_curve(
    f: Callable, kind: str, counts: tuple[int, ...] = NODE_COUNTS
) -> Curve:
    """The largest error of the Lagrange form over [-1, 1] as the nodes grow in number."""
    place = {
        "equispaced": interpolation.equispaced,
        "chebyshev": interpolation.chebyshev,
    }[kind]
    errors = []
    for n in counts:
        nodes = place(-1.0, 1.0, n)
        errors.append(
            float(
                np.max(np.abs(interpolation.lagrange(nodes, f(nodes), GRID) - f(GRID)))
            )
        )
    return Curve(kind, counts, tuple(errors))


def narrowing_order(nodes: int) -> float:
    """The order in h of `nodes` equally spaced nodes on [0, h], as h halves: the number of nodes."""
    widths = [2.0**-k for k in range(6)]
    errors = []
    for h in widths:
        x = interpolation.equispaced(0.0, h, nodes)
        t = np.linspace(0, h, 201)
        polynomial = interpolation.newton_polynomial(x, np.exp(x))
        errors.append(float(np.max(np.abs(polynomial(t) - np.exp(t)))))
    return step_order(widths, errors, floor=1e-13)


# --- quadrature ----------------------------------------------------------------------------------------------

RULES = {"trapezoid": (trapezoid, 2), "simpson": (simpson, 4)}


def quadrature_curve(rule: str, dtype: type = np.float64, largest: int = 20) -> Curve:
    """The error of the integral of exp over [0, 1], which is e - 1, with 2, 4, 8, ... panels."""
    counts = tuple(2**k for k in range(1, largest + 1))
    function, order = RULES[rule]
    errors = tuple(
        abs(function(np.exp, 0.0, 1.0, n, dtype) - math.expm1(1)) for n in counts
    )
    return Curve(f"{rule}, {np.dtype(dtype).name}", counts, errors, order)


def square_root_orders() -> dict[str, float]:
    """The orders on sqrt(x) over [0, 1], whose slope is infinite at 0: both rules fall to 3/2."""
    counts = [2**k for k in range(4, 15)]
    return {
        name: step_order(
            [1 / n for n in counts],
            [abs(rule(np.sqrt, 0.0, 1.0, n) - 2 / 3) for n in counts],
        )
        for name, (rule, _) in RULES.items()
    }


# --- initial value problems ----------------------------------------------------------------------------------

ORDERS = {"euler": 1, "rk4": 4, "dormand-prince": 5}


def ode_curve(
    method: str,
    problem: problems.InitialValueProblem = problems.RUMOUR,
    dtype: type = np.float64,
    largest: int = 12,
) -> Curve:
    """The largest error over the interval with 4, 8, 16, ... steps."""
    counts = tuple(2**k for k in range(2, largest + 1))
    errors = []
    for n in counts:
        run = solve_fixed(
            method, problem.f, problem.t0, problem.y0, problem.t1, n, dtype
        )
        errors.append(float(np.max(np.abs(run.y.astype(float) - problem.exact(run.t)))))
    return Curve(
        f"{method}, {np.dtype(dtype).name}", counts, tuple(errors), ORDERS[method]
    )


@cache
def stability_limit(method: str) -> float:
    """The largest h |lambda| for which the method does not amplify y' = -|lambda| y, by bisection."""
    return -bisection(
        lambda z: abs(amplification(method, z)) - 1, -10.0, -1.0, tol=1e-13
    ).root


@dataclass(frozen=True)
class StiffRow:
    """The largest error of each method on the thermostat with `steps` steps, or infinity when it blew up."""

    steps: int
    product: float  # h |lambda|
    errors: dict[str, float]


def stiff_table(
    counts: tuple[int, ...] = (20, 30, 35, 37, 45, 49, 51, 60, 100),
) -> list[StiffRow]:
    problem = problems.THERMOSTAT
    rows = []
    for n in counts:
        errors = {}
        for method in ("euler", "rk4"):
            try:
                run = solve_fixed(
                    method, problem.f, problem.t0, problem.y0, problem.t1, n
                )
                errors[method] = float(np.max(np.abs(run.y - problem.exact(run.t))))
            except DivergedError:
                errors[method] = np.inf
        product = (problem.t1 - problem.t0) / n * problems.THERMOSTAT_RATE
        rows.append(StiffRow(n, product, errors))
    return rows


@dataclass(frozen=True)
class AdaptiveRow:
    rtol: float
    steps: int
    rejected: int
    evaluations: int
    error: float


def adaptive_table(
    problem: problems.InitialValueProblem, tolerances: tuple[float, ...]
) -> list[AdaptiveRow]:
    rows = []
    for rtol in tolerances:
        run = adaptive(problem.f, problem.t0, problem.y0, problem.t1, rtol, rtol / 100)
        error = float(np.max(np.abs(run.y - problem.exact(run.t))))
        rows.append(AdaptiveRow(rtol, run.steps, run.rejected, run.evaluations, error))
    return rows


@dataclass(frozen=True)
class DescentRow:
    """Gradient descent on the four points with a step of `share` / L: the loss above its minimum, per step."""

    share: float
    rate: float
    gaps: tuple[float, ...]


def descent_as_euler(
    shares: tuple[float, ...] = (0.5, 1.0, 1.9, 2.1), steps: int = 40
) -> list[DescentRow]:
    """Euler on the gradient flow z' = -(H z - g) with step h is gradient descent with learning rate h."""
    hessian, side = problems.regression_system()
    best = solve(hessian, side)
    steepest = spectral_radius(hessian)

    def flow(_t: float, z: np.ndarray) -> np.ndarray:
        return side - hessian @ z

    rows = []
    for share in shares:
        rate = share / steepest
        run = solve_fixed("euler", flow, 0.0, (0.0, 0.0), rate * steps, steps)
        gaps = tuple(float((z - best) @ hessian @ (z - best)) / 2 for z in run.y)
        rows.append(DescentRow(share, rate, gaps))
    return rows


# --- the table of orders -------------------------------------------------------------------------------------


@dataclass(frozen=True)
class OrderRow:
    method: str
    problem: str
    quantity: str  # "order" or "rate"
    theory: float
    measured: float
    tolerance: float

    @property
    def agrees(self) -> bool:
        return abs(self.measured - self.theory) <= self.tolerance


def order_table() -> list[OrderRow]:
    """Each method with the order, or the rate, that theory gives it and the one measured here."""
    roots = {curve.name: curve for curve in root_curves()}
    high = root_orders()
    duck = "the depth of the duck"
    rows = [
        OrderRow(
            "bisection",
            duck,
            "rate",
            0.5,
            iteration_rate(roots["bisection"].errors, floor=1e-14),
            0.03,
        ),
        OrderRow("newton", duck, "order", 2.0, high["newton"], 0.01),
        OrderRow("secant", duck, "order", GOLDEN, high["secant"], 0.02),
        OrderRow(
            "newton",
            "a double root",
            "rate",
            0.5,
            iteration_rate(roots["newton, double root"].errors, floor=1e-6),
            0.01,
        ),
    ]
    for n in (4, 8, 16):
        study = sweep_study(n)
        rows.append(
            OrderRow(
                "gauss-seidel",
                f"{n} llama stalls",
                "rate",
                study.radius,
                study.rate,
                1e-4,
            )
        )
    for nodes in (2, 3, 4, 5):
        rows.append(
            OrderRow(
                "interpolation",
                f"exp, {nodes} nodes on [0, h]",
                "order",
                nodes,
                narrowing_order(nodes),
                0.1,
            )
        )
    for rule, (_, order) in RULES.items():
        curve = quadrature_curve(rule, largest=14)
        measured = step_order([1 / n for n in curve.counts], curve.errors, floor=1e-13)
        rows.append(OrderRow(rule, "exp over [0, 1]", "order", order, measured, 0.02))
    for rule, measured in square_root_orders().items():
        rows.append(OrderRow(rule, "sqrt over [0, 1]", "order", 1.5, measured, 0.02))
    for method in STEPS:
        for problem in (problems.RUMOUR, problems.CUCKOO):
            curve = ode_curve(method, problem, largest=10)
            measured = step_order(
                [1 / n for n in curve.counts], curve.errors, floor=1e-12
            )
            rows.append(
                OrderRow(
                    method,
                    f"the {problem.name}",
                    "order",
                    ORDERS[method],
                    measured,
                    0.15,
                )
            )
    return rows
