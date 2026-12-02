"""The text of each command, as lists of lines, from the same functions that another program would call."""

import math
from pathlib import Path

import numpy as np
from linear_algebra import condition_number, solve
from linear_algebra.formatting import Style, number
from linear_algebra.matrix_file import read_matrix_file
from scipy.integrate import quad, solve_ivp

from numerical_methods import interpolation, studies
from numerical_methods.compare import compare
from numerical_methods.errors import InvalidInputError, NotConvergedError
from numerical_methods.expression import Expression
from numerical_methods.linear_systems import convergence, dominant_order, gauss_seidel
from numerical_methods.ode import adaptive, solve_fixed
from numerical_methods.problems import INITIAL_VALUE_PROBLEMS, InitialValueProblem
from numerical_methods.quadrature import doubling_estimate, simpson, trapezoid
from numerical_methods.roots import Root, bisection, newton, secant

SHOWN = 12  # rows of a table of iterations before it is shortened


def mark(ok: bool, style: Style) -> str:
    return style.green("ok ") if ok else style.red("off")


def table(
    header: list[str], rows: list[list[str]], style: Style, words: int = 1
) -> list[str]:
    """Aligned columns: the first `words` to the left, the others to the right. A colour in the last column
    does not disturb the alignment, since nothing follows it."""
    columns = list(zip(header, *rows, strict=True))
    widths = [max(len(cell) for cell in column) for column in columns]
    widths[-1] = widths[-1] if "\033" not in "".join(columns[-1]) else 0

    def line(cells: list[str]) -> str:
        parts = [
            f"{cell:<{w}}" if k < words else f"{cell:>{w}}"
            for k, (cell, w) in enumerate(zip(cells, widths, strict=True))
        ]
        return "  ".join(parts).rstrip()

    return [style.bold(line(header)), *(line(row) for row in rows)]


def shortened(rows: list[list[str]]) -> list[list[str]]:
    """The first and the last rows of a long table, with dots in between."""
    if len(rows) <= SHOWN:
        return rows
    half = SHOWN // 2
    return [*rows[:half], ["..."] * len(rows[0]), *rows[-half:]]


def size(value: float) -> str:
    """The size of an error, in two digits."""
    if value == 0:
        return "0"
    return f"{value:.1e}" if math.isfinite(value) else "overflow"


def largest_error(y: np.ndarray, exact: np.ndarray) -> float:
    return float(np.max(np.abs(y - exact)))


# --- roots ---------------------------------------------------------------------------------------------------


def find_root(
    text: str, method: str, bracket: list[float] | None, start: list[float]
) -> tuple[Root, float]:
    """The root of a formula in x, and the point the method started from."""
    f = Expression(text)
    if method == "bisection":
        if not bracket:
            raise InvalidInputError("Bisection needs an interval: --bracket A B.")
        return bisection(f, *bracket), bracket[0]
    if method == "secant":
        points = start if len(start) == 2 else bracket
        if not points:
            raise InvalidInputError(
                "The secant method needs two points: --start X0 X1."
            )
        return secant(f, *points), points[1]
    if len(start) != 1:
        raise InvalidInputError(
            "Newton needs one point, --start X, and bisection an interval, --bracket A B."
        )
    return newton(f, f.derivative, start[0]), start[0]


def root_report(text: str, run: Root, style: Style) -> list[str]:
    last = "error bound" if run.method == "bisection" else "step"
    rows = [
        [str(k), f"{float(s.x):.15f}", f"{float(s.value):+.1e}", size(float(s.change))]
        for k, s in enumerate(run.steps, start=1)
    ]
    lines = [f"{run.method.capitalize()} on f(x) = {text}", ""]
    if rows:
        lines += table(["k", "x", "f(x)", last], shortened(rows), style, words=0)
        lines.append("")
    lines.append(
        f"root {style.bold(f'{float(run.root):.15f}')} after {run.iterations} iterations, "
        f"where f is {size(float(run.residual))}"
    )
    return lines


# --- linear systems ------------------------------------------------------------------------------------------


def system_report(
    path: str | Path, tol: float, sweeps: int, style: Style
) -> tuple[list[str], bool]:
    """Gauss-Seidel on a matrix file, after what the matrix says about it, and beside the LU of linear_algebra."""
    data = read_matrix_file(path)
    if data.right_side is None or data.right_side.ndim != 1:
        raise InvalidInputError(
            f"{path} needs one right side: end each row of the file with '| b_i'."
        )
    matrix, side = data.matrix, data.right_side
    known = convergence(matrix)
    answers = {True: "yes", False: "no"}
    outlook = (
        f"about {known.sweeps_per_digit:.1f} sweeps per digit"
        if known.converges
        else style.red("1 or more, so it diverges")
    )
    lines = [style.dim(line) for line in data.description]
    lines += [
        "",
        f"strictly diagonally dominant by rows:  {answers[known.dominant]}",
        f"symmetric positive definite:           {answers[known.positive_definite]}",
        f"spectral radius of one sweep:          {known.spectral_radius:.6f}, {outlook}",
        "",
    ]
    direct = solve(matrix, side)
    failure = None
    try:
        run = gauss_seidel(matrix, side, tol=tol, max_sweeps=sweeps)
    except NotConvergedError as error:
        run, failure = error.result, error
    rows = [
        [str(k), *(number(v) if abs(v) < 1e7 else f"{v:.2e}" for v in x), size(r)]
        for k, (x, r) in enumerate(zip(run.history, run.residuals, strict=True))
    ]
    names = [f"x{i + 1}" for i in range(len(matrix))]
    lines += table(["sweep", *names, "residual"], shortened(rows), style, words=0)
    lines.append("")
    if failure:
        lines.append(style.red(str(failure)))
        order = dominant_order(matrix)
        if order and not known.dominant:
            places = " ".join(str(i + 1) for i in order)
            lines.append(
                f"With its rows in the order {places} the matrix is diagonally dominant, and it converges."
            )
        answer = " ".join(number(v) for v in direct)
        lines.append(f"The LU of linear_algebra gives x = ({answer}).")
        return lines, False
    gap = float(np.max(np.abs(run.x - direct)))
    scale = max(1.0, float(np.max(np.abs(direct))))
    lines.append(
        f"{run.sweeps} sweeps; the solution is {size(gap)} away from the LU of linear_algebra"
    )
    return lines, gap <= 10 * tol * condition_number(matrix) * scale


# --- interpolation -------------------------------------------------------------------------------------------


def interpolation_report(
    text: str, a: float, b: float, count: int, kind: str, style: Style
) -> list[str]:
    f = Expression(text)
    if count < 1:
        raise InvalidInputError("There must be at least 1 node.")
    if not a < b:
        raise InvalidInputError("The interval must have A < B.")
    place = (
        interpolation.equispaced if kind == "equispaced" else interpolation.chebyshev
    )
    nodes = place(a, b, count)
    values = np.broadcast_to(f(nodes), nodes.shape)
    differences = interpolation.divided_differences(nodes, values)
    lines = [f"{count} {kind} nodes of f(x) = {text} on [{a:g}, {b:g}]", ""]
    if count <= 7:
        rows = [
            [number(x, 5), *("" if np.isnan(v) else number(v, 5) for v in row)]
            for x, row in zip(nodes, differences, strict=True)
        ]
        header = ["x", "f(x)", *(f"order {k}" for k in range(1, count))]
        lines.append("Divided differences; the first row holds the coefficients:")
        lines += table(header, rows, style, words=0)
        lines.append("")
    t = np.linspace(a, b, 2001)
    exact = np.broadcast_to(f(t), t.shape)
    by_newton = interpolation.newton_polynomial(nodes, values)(t)
    by_lagrange = interpolation.lagrange(nodes, values, t)
    worst = t[int(np.argmax(np.abs(by_lagrange - exact)))]
    growth = interpolation.lebesgue_constant(nodes, t)
    lines += [
        f"largest error, Lagrange form:  {size(largest_error(by_lagrange, exact))}, at x = {worst:.4f}",
        f"largest error, Newton form:    {size(largest_error(by_newton, exact))}",
        f"the two forms differ by        {size(largest_error(by_newton, by_lagrange))}",
        f"errors in the values grow by up to {growth:,.1f} times (the Lebesgue constant of the nodes)",
    ]
    return lines


# --- quadrature ----------------------------------------------------------------------------------------------


def integral_report(
    text: str, a: float, b: float, panels: int, style: Style
) -> list[str]:
    """Both rules with panels / 8, / 4, / 2 and panels, beside scipy.integrate.quad."""
    f = Expression(text)
    if panels < 16 or panels % 16:
        raise InvalidInputError(
            f"--panels must be a multiple of 16, so that it can be halved three times, not {panels}."
        )
    counts = [panels // 8, panels // 4, panels // 2, panels]
    values = {
        "trapezoid": [trapezoid(f, a, b, n) for n in counts],
        "simpson": [simpson(f, a, b, n) for n in counts],
    }
    reference, trust = quad(lambda x: float(f(x)), a, b, limit=200)
    rows = []
    for k, n in enumerate(counts):
        row = [str(n)]
        for results in values.values():
            error = abs(results[k] - reference)
            before = abs(results[k - 1] - reference) if k else 0.0
            ratio = f"{before / error:.2f}" if before and error else "-"
            row += [f"{results[k]:.12f}", size(error), ratio]
        rows.append(row)
    header = ["panels", "trapezoid", "error", "ratio", "simpson", "error", "ratio"]
    estimate = abs(doubling_estimate(*values["simpson"][-2:], 4))
    return [
        f"The integral of f(x) = {text} from {a:g} to {b:g}",
        "",
        *table(header, rows, style, words=0),
        "",
        "ratio: how many times smaller than with half the panels; 4 for order 2, 16 for order 4",
        f"error of simpson estimated from its last two rows alone: {size(estimate)}",
        f"scipy.integrate.quad, the reference: {reference:.12f}, give or take {size(trust)}",
    ]


# --- initial value problems ----------------------------------------------------------------------------------


def problem_from(
    text: str, t0: float, y0: float, t1: float, exact: str | None
) -> InitialValueProblem:
    """A named problem, or y' = a formula in t and y, whose solution is a formula in t or comes from SciPy."""
    if text in INITIAL_VALUE_PROBLEMS:
        return INITIAL_VALUE_PROBLEMS[text]
    f = Expression(text, ("t", "y"))
    if not t0 < t1:
        raise InvalidInputError("The end, --to, must come after the start, --from T0.")

    def by_scipy(t: np.ndarray) -> np.ndarray:
        run = solve_ivp(f, (t0, t1), [y0], "DOP853", t, rtol=1e-12, atol=1e-13)
        if not run.success or not np.all(np.isfinite(run.y)):
            raise InvalidInputError(
                f"SciPy could not follow the solution up to t = {t1:g}, so there is nothing to compare with. Does "
                "it have a bound there? Try an earlier --to."
            )
        return run.y[0]

    solution = by_scipy if exact is None else Expression(exact, ("t",))
    return InitialValueProblem("typed", "", f"y' = {text}", f, t0, y0, t1, solution)


def ode_report(
    problem: InitialValueProblem, steps: int, rtol: float, style: Style
) -> list[str]:
    start = " ".join(f"{v:g}" for v in np.atleast_1d(problem.y0))
    lines = [
        f"{problem.formula}, from y({problem.t0:g}) = {start} to t = {problem.t1:.6g}"
    ]
    if problem.story:
        lines.append(style.dim(problem.story))
    rows = []
    for n in (steps, 2 * steps, 4 * steps):
        row = [str(n)]
        for method in ("euler", "rk4"):
            try:
                run = solve_fixed(
                    method, problem.f, problem.t0, problem.y0, problem.t1, n
                )
                row.append(size(largest_error(run.y, problem.exact(run.t))))
            except NotConvergedError:
                row.append("overflow")
        rows.append(row)
    lines += ["", "The largest error over the interval:"]
    lines += table(["steps", "euler", "rk4"], rows, style, words=0)
    run = adaptive(problem.f, problem.t0, problem.y0, problem.t1, rtol, rtol / 100)
    error = largest_error(run.y, problem.exact(run.t))
    widths = np.diff(run.t)
    end = " ".join(number(v, 9) for v in np.atleast_1d(run.y[-1]))
    summary = (
        f"adaptive, with a relative tolerance of {rtol:g}: {run.steps} steps from {widths.min():.3g} to "
        f"{widths.max():.3g} long, {run.rejected} rejected; largest error {size(error)}"
    )
    lines += [
        "",
        summary,
        f"y({run.t[-1]:.6g}) = {end}",
    ]
    return lines


# --- studies -------------------------------------------------------------------------------------------------


def orders_report(style: Style) -> tuple[list[str], bool]:
    """The table of orders, and where rounding takes over from the error of each method."""
    rows = studies.order_table()
    cells = [
        [r.method, r.problem, r.quantity, f"{r.theory:.4f}", f"{r.measured:.4f}"]
        for r in rows
    ]
    for cell, row in zip(cells, rows, strict=True):
        cell.append(mark(row.agrees, style))
    curves = [
        ("trapezoid, 32 bits", studies.quadrature_curve("trapezoid", np.float32, 16)),
        ("simpson, 32 bits", studies.quadrature_curve("simpson", np.float32, 16)),
        ("simpson, 64 bits", studies.quadrature_curve("simpson", largest=16)),
        ("euler, 16 bits", studies.ode_curve("euler", dtype=np.float16)),
        ("rk4, 32 bits", studies.ode_curve("rk4", dtype=np.float32)),
        ("rk4, 64 bits", studies.ode_curve("rk4", largest=14)),
        ("exp, equispaced nodes", studies.interpolation_curve(np.exp, "equispaced")),
        ("exp, chebyshev nodes", studies.interpolation_curve(np.exp, "chebyshev")),
    ]
    units = ["panels"] * 3 + ["steps"] * 3 + ["nodes"] * 2
    turning = [
        [name, f"{c.turning[0]} {unit}", size(c.turning[1]), size(c.errors[-1])]
        for (name, c), unit in zip(curves, units, strict=True)
    ]
    lines = [
        *table(
            ["method", "problem", "", "theory", "measured", ""], cells, style, words=3
        ),
        "",
        "order p: an error of C h^p, or |e_(k+1)| = C |e_k|^p for an iteration; rate: the factor of each iteration",
        "Newton and the secant method are measured with 600 digits: a double has room for three or four steps.",
        "",
        "Where rounding takes over from the error of the method:",
        *table(["", "from", "error there", "error at the end"], turning, style),
    ]
    return lines, all(r.agrees for r in rows)


def stiff_report(style: Style) -> list[str]:
    """The longest stable step, on a stiff problem and in the gradient descent of a regression."""
    limits = {m: studies.stability_limit(m) for m in ("euler", "rk4")}
    rows = []
    for r in studies.stiff_table():
        errors = [
            size(r.errors[m]) + ("*" if r.product > limits[m] else " ") for m in limits
        ]
        rows.append([str(r.steps), f"{r.product:.3f}", *errors])
    descent = [
        [f"{r.share:g}", f"{r.rate:.4f}", *(size(r.gaps[k]) for k in (0, 10, 40))]
        for r in studies.descent_as_euler()
    ]
    return [
        "y' = -50 (y - cos t) - sin t, y(0) = 1, from t = 0 to 2; the solution is cos t",
        f"An error shrinks while 50 h is below {limits['euler']:.4f} for Euler and {limits['rk4']:.4f} for rk4.",
        "",
        *table(["steps", "50 h", "euler ", "rk4 "], rows, style, words=0),
        "*: the step is past the limit",
        "",
        "Gradient descent on the regression of four points is Euler on z' = -grad J(z), and its limit is a",
        "learning rate of 2 / L, with L the largest eigenvalue of the Hessian.",
        "",
        *table(
            ["rate * L", "rate", "J - J* at first", "after 10", "after 40"],
            descent,
            style,
            words=0,
        ),
    ]


def compare_report(seed: int, trials: int, style: Style) -> tuple[list[str], bool]:
    if trials < 1:
        raise InvalidInputError("--trials must be at least 1.")
    rows = compare(seed, trials)
    cells = [
        [r.routine, r.reference, size(r.difference), f"{r.allowed:.0e}"] for r in rows
    ]
    for cell, row in zip(cells, rows, strict=True):
        cell.append(mark(row.agrees, style))
    header = ["routine", "reference", "largest difference", "allowed", ""]
    return table(header, cells, style, words=2), all(r.agrees for r in rows)
