"""The same problems solved here and by SciPy and NumPy, with the largest difference."""

from dataclasses import dataclass

import numpy as np
from scipy import integrate, optimize
from scipy.interpolate import BarycentricInterpolator, KroghInterpolator

from numerical_methods import interpolation, problems
from numerical_methods.linear_systems import gauss_seidel
from numerical_methods.ode import adaptive, rk4
from numerical_methods.quadrature import simpson, trapezoid
from numerical_methods.roots import bisection, newton, secant


@dataclass(frozen=True)
class ComparisonRow:
    routine: str
    reference: str
    difference: float
    allowed: float

    @property
    def agrees(self) -> bool:
        return self.difference <= self.allowed


def _gap(got: object, want: object) -> float:
    got, want = np.asarray(got, dtype=float), np.asarray(want, dtype=float)
    return float(np.max(np.abs(got - want)) / max(1.0, float(np.max(np.abs(want)))))


def compare(seed: int = 2026, trials: int = 20) -> list[ComparisonRow]:
    """Each routine on `trials` random problems, against the routine of SciPy or NumPy for the same thing.

    SciPy's newton runs the secant method when it is given no derivative.
    """
    rng = np.random.default_rng(seed)
    worst: dict[tuple[str, str, float], float] = {}

    def note(routine: str, reference: str, allowed: float, gap: float) -> None:
        key = (routine, reference, allowed)
        worst[key] = max(worst.get(key, 0.0), gap)

    for _ in range(trials):
        shift, size = rng.uniform(-5, 5), rng.uniform(0.2, 3)

        def f(x, shift=shift, size=size):
            return size * x**3 + x + shift

        def slope(x, size=size):
            return 3 * size * x**2 + 1

        roots = {
            "bisection": bisection(f, -6.0, 6.0).root,
            "newton": newton(f, slope, 1.0).root,
            "secant": secant(f, 1.0, 1.5).root,
        }
        halved = optimize.bisect(f, -6.0, 6.0, xtol=1e-12)
        tangent = optimize.newton(f, 1.0, slope, tol=1e-13)
        chord = optimize.newton(f, 1.0, x1=1.5, tol=1e-13)
        note("bisection", "optimize.bisect", 1e-11, _gap(roots["bisection"], halved))
        note("newton", "optimize.newton, fprime", 1e-12, _gap(roots["newton"], tangent))
        note("secant", "optimize.newton", 1e-11, _gap(roots["secant"], chord))

        n = int(rng.integers(2, 12))
        matrix = rng.normal(size=(n, n))
        matrix += np.diag(np.abs(matrix).sum(axis=1) + 0.5)
        side = rng.normal(size=n)
        swept = gauss_seidel(matrix, side, tol=1e-14).x
        direct = np.linalg.solve(matrix, side)
        note("gauss_seidel", "numpy.linalg.solve", 1e-11, _gap(swept, direct))

        nodes = np.cumsum(rng.uniform(0.5, 1.5, 6))
        values, t = rng.normal(size=6), np.linspace(nodes[0], nodes[-1], 101)
        lagrange = interpolation.lagrange(nodes, values, t)
        newtonian = interpolation.newton_polynomial(nodes, values)(t)
        barycentric = BarycentricInterpolator(nodes, values)(t)
        krogh = KroghInterpolator(nodes, values)(t)
        note("lagrange", "BarycentricInterpolator", 1e-11, _gap(lagrange, barycentric))
        note("newton_polynomial", "KroghInterpolator", 1e-11, _gap(newtonian, krogh))

        panels = 2 * int(rng.integers(1, 40))
        a, b = sorted(rng.uniform(-3, 3, 2))
        grid = np.linspace(a, b, panels + 1)
        for name, rule in (("trapezoid", trapezoid), ("simpson", simpson)):
            reference = getattr(integrate, name)(np.cos(grid), x=grid)
            gap = _gap(rule(np.cos, a, b, panels), reference)
            note(name, f"integrate.{name}", 1e-12, gap)

    for problem in problems.INITIAL_VALUE_PROBLEMS.values():
        span, y0 = (problem.t0, problem.t1), np.atleast_1d(problem.y0)
        tight = integrate.solve_ivp(
            problem.f, span, y0, method="DOP853", rtol=1e-12, atol=1e-13
        ).y[:, -1]
        fine = rk4(problem.f, problem.t0, y0, problem.t1, 4000).y[-1]
        free = adaptive(problem.f, problem.t0, y0, problem.t1, 1e-10, 1e-12).y[-1]
        note("rk4", "solve_ivp, DOP853", 1e-10, _gap(fine, tight))
        note("adaptive", "solve_ivp, DOP853", 1e-8, _gap(free, tight))
    return [
        ComparisonRow(routine, reference, gap, allowed)
        for (routine, reference, allowed), gap in worst.items()
    ]
