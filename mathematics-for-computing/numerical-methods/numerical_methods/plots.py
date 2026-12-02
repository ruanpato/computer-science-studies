"""The charts, as SVG files drawn from the numbers of `studies`, each with its formula typeset by matplotlib."""

from collections.abc import Callable, Iterable
from itertools import pairwise
from pathlib import Path

import matplotlib

matplotlib.use("svg")

import matplotlib.pyplot as plt
import numpy as np

from numerical_methods import interpolation, problems, studies
from numerical_methods.errors import InvalidInputError
from numerical_methods.ode import solve_fixed
from numerical_methods.roots import Root

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e1e0d9", "#fcfcfb"
LOOK = {
    "axes.axisbelow": True,
    "axes.edgecolor": "#c3c2b7",
    "axes.facecolor": SURFACE,
    "axes.grid": True,
    "axes.labelcolor": MUTED,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.titlecolor": INK,
    "axes.titlelocation": "left",
    "axes.titlesize": 10,
    "figure.facecolor": SURFACE,
    "font.size": 9,
    "grid.color": GRID,
    "grid.linewidth": 0.7,
    "legend.frameon": False,
    "legend.handlelength": 3.2,
    "lines.linewidth": 2.0,
    "lines.markersize": 5,
    "svg.hashsalt": "numerical-methods",
    "xtick.color": MUTED,
    "ytick.color": MUTED,
}
ZERO = 5e-17  # where a chart with a logarithmic axis puts an error of exactly 0


def _save(figure: plt.Figure, folder: Path, name: str) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    figure.tight_layout()
    figure.savefig(folder / name, metadata={"Date": None})
    plt.close(figure)
    return folder / name


def _curve(axes: plt.Axes, curve: studies.Curve, label: str, **look: object) -> None:
    axes.plot(curve.counts, np.maximum(curve.errors, ZERO), label=label, **look)


def _mark(
    axes: plt.Axes, curve: studies.Curve, name: bool = True, **place: object
) -> None:
    """A ring where rounding takes over, and its count beside it."""
    if curve.turning is None:
        return
    count, error = curve.turning
    axes.plot(
        [count], [max(error, ZERO)], "o", ms=11, mfc="none", mec=INK, mew=1.2, zorder=5
    )
    if not name:
        return
    axes.annotate(
        f"rounding from {count}",
        (count, max(error, ZERO)),
        **({"textcoords": "offset points", "xytext": (8, 8)} | place),
        color=INK,
        fontsize=8,
    )


def _slope(axes: plt.Axes, curve: studies.Curve, order: int) -> None:
    """The line C n^-order through the third point of the curve, down to the last one above rounding."""
    last = curve.turning[0] if curve.turning else curve.counts[-1]
    counts = np.array([n for n in curve.counts if n <= last], dtype=float)
    axes.plot(
        counts,
        curve.errors[2] * (counts / curve.counts[2]) ** -float(order),
        ":",
        color=MUTED,
        lw=1.3,
        zorder=1,
    )


def roots_chart(folder: Path) -> Path:
    curves = {curve.name: curve for curve in studies.root_curves()}
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.6, 4.2), sharey=True)
    for name, label, colour, marker in (
        ("bisection", "bisection: 1/2 per iteration", BLUE, "o"),
        ("secant", "secant: order 1.618", ORANGE, "^"),
        ("newton", "Newton: order 2", AQUA, "s"),
    ):
        _curve(left, curves[name], label, color=colour, marker=marker)
    left.set(
        title="A simple root: the depth of the duck\n$x_{k+1} = x_k - f(x_k)/f'(x_k)$, $f = x^3 - 3x^2 + 1$",
        xlabel="iteration",
        ylabel="error",
        yscale="log",
    )
    _curve(
        right,
        curves["newton, double root"],
        "Newton: 1/2 per iteration",
        color=AQUA,
        marker="s",
    )
    right.set(
        title="A double root: the same method\n$f = x^2 - 2x + 1$, $f(1) = f'(1) = 0$",
        xlabel="iteration",
    )
    for axes, level, text, place in (
        (left, studies.EPS, "$\\varepsilon$", 0.25),
        (right, studies.EPS**0.5, "$\\sqrt{\\varepsilon}$", 0.02),
    ):
        axes.axhline(level, color=MUTED, lw=1, ls="--")
        axes.annotate(
            f"rounding: about {text}",
            (place, level),
            xycoords=("axes fraction", "data"),
            xytext=(0, 4),
            textcoords="offset points",
            fontsize=8,
        )
        axes.legend(loc="upper right")
    return _save(figure, folder, "roots.svg")


def gauss_seidel_chart(folder: Path) -> Path:
    figure, axes = plt.subplots(figsize=(7.2, 4.4))
    for n, colour, marker in ((4, BLUE, "o"), (8, ORANGE, "^"), (16, AQUA, "s")):
        study = studies.sweep_study(n)
        _curve(
            axes,
            study.curve,
            f"{n} stalls, $\\rho$ = {study.radius:.4f}",
            color=colour,
            marker=marker,
            markevery=0.1,
        )
        sweeps = np.array(study.curve.counts)
        theory = study.curve.errors[0] * study.radius ** sweeps.astype(float)
        shown = theory > studies.EPS
        axes.plot(sweeps[shown], theory[shown], ":", color=MUTED, lw=1.3)
    axes.axhline(studies.EPS, color=MUTED, lw=1, ls="--")
    axes.annotate("$\\varepsilon$", (1300, studies.EPS * 1.6), fontsize=9)
    axes.set(
        title="Gauss-Seidel on a row of llamas\n"
        "$x^{(k+1)} = (L+D)^{-1}(b - U x^{(k)})$, dotted: $\\rho(T)^k$",
        xlabel="sweep",
        ylabel="largest error / largest temperature",
        yscale="log",
    )
    axes.legend()
    return _save(figure, folder, "gauss-seidel.svg")


def interpolation_chart(folder: Path) -> Path:
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.6, 4.2))
    for axes, f in ((left, problems.runge), (right, np.exp)):
        for kind, label, colour, marker in (
            ("equispaced", "equally spaced nodes", BLUE, "o"),
            ("chebyshev", "Chebyshev nodes", ORANGE, "^"),
        ):
            curve = studies.interpolation_curve(f, kind)
            _curve(axes, curve, label, color=colour, marker=marker)
            if f is np.exp:
                _mark(axes, curve, kind == "chebyshev", xytext=(-12, -16))
        axes.set(xlabel="nodes", yscale="log")
        axes.legend(loc="upper left" if f is problems.runge else "upper center")
    left.set(
        title="Runge's function: the nodes are the problem\n$f(x) = 1/(1 + 25 x^2)$ on $[-1, 1]$",
        ylabel="largest error over the interval",
    )
    right.set(
        title="The exponential: rounding is the problem\n"
        "rounding is amplified by up to $\\Lambda_n = \\max_t \\sum_i |\\ell_i(t)|$"
    )
    right.set_ylim(1e-16, 1e5)
    return _save(figure, folder, "interpolation.svg")


def runge_chart(folder: Path, nodes: int = 13) -> Path:
    figure, axes = plt.subplots(figsize=(7.2, 4.4))
    t = studies.GRID
    axes.plot(t, problems.runge(t), color=MUTED, lw=1.4, label="$1/(1 + 25x^2)$")
    for place, label, colour, marker in (
        (interpolation.equispaced, "equally spaced", BLUE, "o"),
        (interpolation.chebyshev, "Chebyshev", ORANGE, "^"),
    ):
        x = place(-1.0, 1.0, nodes)
        values = problems.runge(x)
        axes.plot(t, interpolation.lagrange(x, values, t), color=colour, label=label)
        axes.plot(x, values, marker, color=colour)
    axes.set(
        title=f"The polynomial of degree {nodes - 1} through {nodes} points of Runge's function\n"
        "$p(t) = \\sum_i y_i \\, \\ell_i(t)$",
        xlabel="t",
    )
    axes.legend(loc="lower center")
    return _save(figure, folder, "runge.svg")


def _precision_chart(
    axes: plt.Axes, curves: Iterable[tuple[studies.Curve, str, str, str]]
) -> None:
    for curve, label, colour, marker in curves:
        _curve(
            axes,
            curve,
            label,
            color=colour,
            marker=marker,
            ls="-" if "64" in label else "--",
        )
        _mark(axes, curve)
        if "64" in label:
            _slope(axes, curve, int(curve.order))
    axes.set(xscale="log", yscale="log")
    axes.legend(loc="lower left")


def quadrature_chart(folder: Path) -> Path:
    figure, axes = plt.subplots(figsize=(7.2, 4.8))
    _precision_chart(
        axes,
        [
            (studies.quadrature_curve(rule, dtype), f"{rule}, {bits} bits", colour, m)
            for rule, colour, m in (("trapezoid", BLUE, "o"), ("simpson", ORANGE, "^"))
            for dtype, bits in ((np.float64, 64), (np.float32, 32))
        ],
    )
    axes.set(
        title="$\\int_0^1 e^x dx = e - 1$: errors $O(h^2)$ and $O(h^4)$, until rounding\n"
        "$T = h(\\frac{f_0}{2} + f_1 + \\cdots + \\frac{f_n}{2})$, "
        "$S = \\frac{h}{3}(f_0 + 4f_1 + 2f_2 + \\cdots + f_n)$",
        xlabel="panels",
        ylabel="error",
    )
    return _save(figure, folder, "quadrature.svg")


def ode_chart(folder: Path) -> Path:
    figure, axes = plt.subplots(figsize=(7.2, 4.8))
    _precision_chart(
        axes,
        [
            (studies.ode_curve("euler", largest=14), "Euler, 64 bits", BLUE, "o"),
            (
                studies.ode_curve("euler", dtype=np.float16),
                "Euler, 16 bits",
                BLUE,
                "o",
            ),
            (
                studies.ode_curve("rk4", largest=15),
                "Runge-Kutta 4, 64 bits",
                ORANGE,
                "^",
            ),
            (
                studies.ode_curve("rk4", dtype=np.float32),
                "Runge-Kutta 4, 32 bits",
                ORANGE,
                "^",
            ),
        ],
    )
    axes.set(
        title="A rumour among capybaras, $y' = 2y(1 - y)$: errors $O(h)$ and $O(h^4)$, until rounding\n"
        "$y_{k+1} = y_k + h f(t_k, y_k)$ and $y_{k+1} = y_k + \\frac{h}{6}(k_1 + 2k_2 + 2k_3 + k_4)$",
        xlabel="steps",
        ylabel="largest error",
    )
    return _save(figure, folder, "ode.svg")


def stiff_chart(folder: Path) -> Path:
    problem = problems.THERMOSTAT
    figure, (left, right) = plt.subplots(1, 2, figsize=(9.6, 4.2))
    counts = tuple(range(20, 121))
    rows = studies.stiff_table(counts)
    for method, label, colour in (
        ("euler", "Euler", BLUE),
        ("rk4", "Runge-Kutta 4", ORANGE),
    ):
        left.plot(
            counts, [row.errors[method] for row in rows], color=colour, label=label
        )
        limit = (
            (problem.t1 - problem.t0)
            * problems.THERMOSTAT_RATE
            / studies.stability_limit(method)
        )
        left.axvline(limit, color=colour, lw=1, ls=":")
        left.annotate(
            f"$h\\lambda$ = {studies.stability_limit(method):.3f}",
            (limit, 1e14),
            xytext=(4, 0) if method == "euler" else (-4, 0),
            textcoords="offset points",
            ha="left" if method == "euler" else "right",
            fontsize=8,
        )
    left.set(
        title="One step too few, and the error explodes\n$y' = -50 (y - \\cos t) - \\sin t$, $y = \\cos t$",
        xlabel="steps",
        ylabel="largest error",
        yscale="log",
    )
    left.legend(loc="upper right")
    t = np.linspace(problem.t0, problem.t1, 200)
    right.plot(t, problem.exact(t), color=MUTED, lw=1.4, label="$\\cos t$")
    for steps, colour, marker in ((45, ORANGE, "^"), (55, BLUE, "o")):
        run = solve_fixed("euler", problem.f, problem.t0, problem.y0, problem.t1, steps)
        right.plot(
            run.t,
            run.y,
            color=colour,
            marker=marker,
            ms=3,
            lw=1.2,
            label=f"{steps} steps",
        )
    right.set(
        title="Euler on both sides of the limit of 50 steps\neach step multiplies the error by $1 - h\\lambda$",
        xlabel="t",
        ylim=(-3, 3),
    )
    right.legend(loc="upper left")
    return _save(figure, folder, "stiff.svg")


def descent_chart(folder: Path) -> Path:
    figure, axes = plt.subplots(figsize=(7.2, 4.4))
    looks = ((BLUE, "-"), (AQUA, "-"), (ORANGE, "-"), (INK, "--"))
    for row, (colour, style) in zip(studies.descent_as_euler(), looks, strict=True):
        axes.plot(row.gaps, style, color=colour, label=f"step {row.share:g} / L")
    axes.set(
        title="Gradient descent is Euler on $z' = -\\nabla J(z)$\n"
        "with $J$ the loss of the regression of four points: it diverges past $h = 2/L$",
        xlabel="step",
        ylabel="$J - J^*$",
        yscale="log",
    )
    axes.legend()
    return _save(figure, folder, "descent.svg")


CHARTS: dict[str, Callable[[Path], Path]] = {
    "roots": roots_chart,
    "gauss-seidel": gauss_seidel_chart,
    "interpolation": interpolation_chart,
    "runge": runge_chart,
    "quadrature": quadrature_chart,
    "ode": ode_chart,
    "stiff": stiff_chart,
    "descent": descent_chart,
}


def draw(folder: str | Path, names: Iterable[str] = CHARTS) -> list[Path]:
    """Every chart asked for, in `folder`."""
    with plt.rc_context(LOOK):
        return [CHARTS[name](Path(folder)) for name in names]


def newton_chart(f: Callable, run: Root, start: float, folder: str | Path) -> Path:
    """The curve of f and the tangents that Newton followed, from the point on the curve down to the axis."""
    points = [start, *(float(step.x) for step in run.steps)]
    low, high = min(points), max(points)
    margin = 0.25 * (high - low) or 1.0
    t = np.linspace(low - margin, high + margin, 400)
    values = np.broadcast_to(np.asarray(f(t), dtype=float), t.shape)
    if not np.any(np.isfinite(values)):
        raise InvalidInputError("The function has no finite value near the iterates.")
    with plt.rc_context(LOOK):
        figure, axes = plt.subplots(figsize=(7.2, 4.4))
        axes.plot(t, values, color=BLUE, label="f")
        axes.axhline(0, color=MUTED, lw=1)
        for k, (x, following) in enumerate(pairwise(points)):
            height = float(f(x))
            look = {"color": ORANGE, "lw": 1.3}
            axes.plot([x, x], [0, height], ls=":", **look)
            axes.plot([x, following], [height, 0], label="tangents" * (k == 0), **look)
            axes.plot([x], [height], "o", color=ORANGE)
            if all(abs(x - other) > 0.05 * (high - low) for other in points[:k]):
                axes.annotate(
                    f"$x_{k}$", (x, 0), xytext=(3, -12), textcoords="offset points"
                )
        shown = [float(f(x)) for x in points]
        spread = max(shown) - min(shown) or 1.0
        axes.set_ylim(min(0, *shown) - 0.25 * spread, max(0, *shown) + 0.25 * spread)
        axes.set(
            title="Newton follows each tangent to the axis\n$x_{k+1} = x_k - f(x_k)/f'(x_k)$",
            xlabel="x",
        )
        axes.legend()
        return _save(figure, Path(folder), "newton.svg")
