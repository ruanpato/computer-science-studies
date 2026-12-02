"""The terminal interface: python -m numerical_methods root | solve | interpolate | integrate | ode | orders |
stiff | compare | plot | demo."""

import argparse
import os
import sys
from collections.abc import Sequence
from typing import TextIO

from linear_algebra import LinearAlgebraError
from linear_algebra.formatting import Style
from linear_algebra.matrix_file import MatrixFileError

from numerical_methods import reports
from numerical_methods.errors import InvalidInputError, NumericalError
from numerical_methods.expression import Expression

CHART_NAMES = (
    "roots",
    "gauss-seidel",
    "interpolation",
    "runge",
    "quadrature",
    "ode",
    "stiff",
    "descent",
)


def constant(text: str) -> float:
    """A number typed as a formula without variables, such as 2*pi or 1/3."""
    try:
        return float(Expression(text, ())())
    except NumericalError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def spaced(word: str) -> str:
    """A formula such as -y with a space before it, so that argparse does not take it for an option."""
    negative = word.startswith("-") and not word.startswith("--") and word != "-h"
    return f" {word}" if negative else word


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="numerical_methods",
        description="Classic numerical methods, with the order of convergence of each one measured.",
        epilog='Formulas are typed as in Python, between quotes: "x**3 - 3*x**2 + 1", "exp(-t) * y". They may use '
        "pi, e, sin, cos, tan, atan, exp, log, sqrt, sinh, cosh, tanh and abs. Numbers may be formulas too, "
        "such as pi/2.",
    )
    parser.add_argument(
        "--no-color", action="store_true", help="turn the colours off (NO_COLOR too)"
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    root = commands.add_parser("root", help="find a root of a formula in x")
    root.add_argument("formula")
    root.add_argument(
        "--method",
        choices=("bisection", "newton", "secant"),
        help="by default, bisection with --bracket and newton with --start",
    )
    root.add_argument("--bracket", nargs=2, type=constant, metavar=("A", "B"))
    root.add_argument(
        "--start",
        nargs="+",
        type=constant,
        default=[],
        metavar="X",
        help="one point for newton, two for the secant method",
    )
    root.add_argument(
        "--plot",
        metavar="FOLDER",
        help="draw the tangents that Newton followed, as newton.svg",
    )

    system = commands.add_parser(
        "solve", help="solve the system of a matrix file by Gauss-Seidel"
    )
    system.add_argument(
        "file", help="one row per line, with the right side after a '|'"
    )
    system.add_argument("--tol", type=float, default=1e-12)
    system.add_argument("--max-sweeps", type=int, default=10_000)

    inter = commands.add_parser(
        "interpolate", help="a polynomial through points of a formula in x"
    )
    inter.add_argument("formula")
    inter.add_argument("a", type=constant)
    inter.add_argument("b", type=constant)
    inter.add_argument("--nodes", type=int, default=5)
    inter.add_argument(
        "--kind", choices=("equispaced", "chebyshev"), default="equispaced"
    )

    integral = commands.add_parser(
        "integrate", help="integrate a formula in x by the trapezoid and Simpson rules"
    )
    integral.add_argument("formula")
    integral.add_argument("a", type=constant)
    integral.add_argument("b", type=constant)
    integral.add_argument("--panels", type=int, default=64, help="a multiple of 16")

    ode = commands.add_parser(
        "ode", help="solve y' = f(t, y) by Euler, Runge-Kutta and an adaptive method"
    )
    ode.add_argument(
        "formula", help="a formula in t and y, or rumour, cuckoo or thermostat"
    )
    ode.add_argument(
        "--from",
        dest="start",
        nargs=2,
        type=constant,
        default=(0.0, 1.0),
        metavar=("T0", "Y0"),
    )
    ode.add_argument("--to", type=constant, default=1.0, metavar="T1")
    ode.add_argument("--steps", type=int, default=20)
    ode.add_argument("--rtol", type=float, default=1e-6)
    ode.add_argument(
        "--exact", help="the solution, as a formula in t; SciPy's when absent"
    )

    commands.add_parser(
        "orders",
        help="measure the order of every method, and where rounding takes over",
    )
    commands.add_parser(
        "stiff",
        help="the longest stable step of Euler, Runge-Kutta and gradient descent",
    )
    compared = commands.add_parser("compare", help="every routine against SciPy")
    compared.add_argument("--seed", type=int, default=2026)
    compared.add_argument("--trials", type=int, default=20)

    plot = commands.add_parser("plot", help="write the charts as SVG files")
    plot.add_argument(
        "names",
        nargs="*",
        metavar="NAME",
        help=f"all, or any of {' '.join(CHART_NAMES)}",
    )
    plot.add_argument("--folder", default="build/plots")
    commands.add_parser("demo", help="a scripted session that checks itself")
    return parser.parse_args([spaced(word) for word in argv])


def root_lines(args: argparse.Namespace, style: Style) -> list[str]:
    method = args.method or ("bisection" if args.bracket else "newton")
    if args.plot and method != "newton":
        raise InvalidInputError(
            "--plot draws the tangents of Newton: give it --start X."
        )
    found, start = reports.find_root(args.formula, method, args.bracket, args.start)
    lines = reports.root_report(args.formula, found, style)
    if args.plot:
        from numerical_methods.plots import newton_chart

        path = newton_chart(Expression(args.formula), found, start, args.plot)
        lines.append(f"wrote {path.as_posix()}")
    return lines


def plot_lines(args: argparse.Namespace) -> list[str]:
    from numerical_methods.plots import draw

    unknown = [name for name in args.names if name not in CHART_NAMES]
    if unknown:
        raise InvalidInputError(
            f"There is no chart '{unknown[0]}'. The charts are {', '.join(CHART_NAMES)}."
        )
    paths = draw(args.folder, args.names or CHART_NAMES)
    return [f"wrote {path.as_posix()}" for path in paths]


def run(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    ok = True
    match args.command:
        case "root":
            lines = root_lines(args, style)
        case "solve":
            lines, ok = reports.system_report(
                args.file, args.tol, args.max_sweeps, style
            )
        case "interpolate":
            lines = reports.interpolation_report(
                args.formula, args.a, args.b, args.nodes, args.kind, style
            )
        case "integrate":
            lines = reports.integral_report(
                args.formula, args.a, args.b, args.panels, style
            )
        case "ode":
            problem = reports.problem_from(
                args.formula, *args.start, args.to, args.exact
            )
            lines = reports.ode_report(problem, args.steps, args.rtol, style)
        case "orders":
            lines, ok = reports.orders_report(style)
        case "stiff":
            lines = reports.stiff_report(style)
        case "compare":
            lines, ok = reports.compare_report(args.seed, args.trials, style)
        case "plot":
            lines = plot_lines(args)
        case _:
            from numerical_methods.demo import play

            return play(out, style)
    for line in lines:
        print(line, file=out)
    return 0 if ok else 1


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        return run(args, out, style)
    except (InvalidInputError, MatrixFileError) as error:
        print(error, file=out)
        return 2
    except (NumericalError, LinearAlgebraError) as error:
        print(f"Cannot do it: {error}", file=out)
        return 1
