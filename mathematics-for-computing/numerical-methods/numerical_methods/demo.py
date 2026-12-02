"""A scripted session: nine scenes with the invented problems, each checked against its answer in closed form.

It plays to the end, and exits with status 1 when any check fails.
"""

from pathlib import Path
from typing import TextIO

import numpy as np
from linear_algebra.formatting import Style
from linear_algebra.matrix_file import read_matrix_file

from numerical_methods import interpolation, problems, reports, studies
from numerical_methods.errors import (
    CycleError,
    DivergedError,
    NoSignChangeError,
    NotARootError,
    NumericalError,
)
from numerical_methods.linear_systems import gauss_seidel
from numerical_methods.roots import bisection, newton, secant

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def play(out: TextIO, style: Style) -> int:
    scenes = failures = 0

    def title(text: str) -> None:
        nonlocal scenes
        scenes += 1
        print(style.bold(f"== Scene {scenes}. {text}"), file=out)

    def show(*lines: str) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)
        print(file=out)

    def check(ok: bool, text: str) -> None:
        nonlocal failures
        failures += not ok
        line = f"   checked: {text}" if ok else f"   FAILED: {text}"
        print(style.green(line) if ok else style.red(line), file=out)
        print(file=out)

    def refused(kind: type, action) -> tuple[bool, str]:
        try:
            action()
        except NumericalError as error:
            return type(error) is kind, str(error)
        return False, "nothing was refused"

    title("How deep does a rubber duck float?")
    show(
        "A round duck of radius 1, four times lighter than water, sinks to a depth x with x^3 - 3x^2 + 1 = 0.",
        "Newton follows the tangent, the secant method a line through the last two points, and bisection halves.",
    )
    f = problems.duck
    runs = [
        newton(f, problems.duck_slope, 1.0),
        secant(f, 0.0, 1.0),
        bisection(f, 0.0, 1.0),
    ]
    show(*reports.root_report(problems.DUCK_FORMULA, runs[0], style))
    show(*(f"{run.method}: {run.iterations} iterations" for run in runs))
    check(
        all(abs(run.root - problems.DUCK_DEPTH) < 1e-12 for run in runs)
        and runs[0].iterations < runs[1].iterations < runs[2].iterations,
        "all three find 1 - 2 cos 80 degrees = 0.652703644666...",
    )

    title("Four ways to look for a root and not find it")
    attempts = [
        (
            "x^2 + 1 on [0, 1]",
            NoSignChangeError,
            lambda: bisection(lambda x: x * x + 1, 0.0, 1.0),
        ),
        (
            "1/x on [-1, 2]",
            NotARootError,
            lambda: bisection(lambda x: 1 / x, -1.0, 2.0),
        ),
        (
            "x^3 - 2x + 2 from 0",
            CycleError,
            lambda: newton(lambda x: x**3 - 2 * x + 2, lambda x: 3 * x**2 - 2, 0.0),
        ),
        (
            "atan x from 1.5",
            DivergedError,
            lambda: newton(np.arctan, lambda x: 1 / (1 + x * x), 1.5),
        ),
    ]
    results = [(name, *refused(kind, action)) for name, kind, action in attempts]
    show(*(f"{name}: {message}" for name, _, message in results))
    check(all(ok for _, ok, _ in results), "each one is refused with its own reason")

    title("Six llamas in a row of stalls, by Gauss-Seidel")
    lines, ok = reports.system_report(
        EXAMPLES / "llama-stalls.txt", 1e-12, 10_000, style
    )
    show(*lines)
    study = studies.sweep_study(6)
    check(
        ok and abs(study.rate - study.radius) < 1e-4,
        f"each sweep multiplies the error by cos^2(pi/7) = {study.radius:.4f}, and the answer is LU's",
    )

    title("Two stubborn goats, for whom it diverges")
    lines, converged = reports.system_report(
        EXAMPLES / "stubborn-goats.txt", 1e-12, 10_000, style
    )
    show(*lines)
    goats = read_matrix_file(EXAMPLES / "stubborn-goats.txt")
    swapped = gauss_seidel(goats.matrix[::-1], goats.right_side[::-1])
    check(
        not converged and np.allclose(swapped.x, [2, 1], rtol=0, atol=1e-10),
        f"with the rows swapped it finds (2, 1) in {swapped.sweeps} sweeps",
    )

    title("More points, a worse polynomial: Runge's function")
    rows = []
    for n in (5, 9, 13, 17, 21):
        errors = [
            studies.interpolation_curve(problems.runge, kind, (n,)).errors[0]
            for kind in ("equispaced", "chebyshev")
        ]
        rows.append([str(n), *(f"{e:.3f}" for e in errors)])
    header = ["points", "equally spaced", "chebyshev"]
    show("The largest error on [-1, 1] of the polynomial through n points:")
    show(*reports.table(header, rows, style, words=0))
    nodes = interpolation.equispaced(-1.0, 1.0, 5)
    first = interpolation.newton_polynomial(nodes, problems.runge(nodes))
    second = first.add(0.25, float(problems.runge(0.25)))
    check(
        float(rows[-1][1]) > 50
        and float(rows[-1][2]) < 0.1
        and np.array_equal(first.coefficients, second.coefficients[:-1]),
        "the nodes decide; and in the Newton form one more point adds one coefficient and keeps the others",
    )

    title("Areas under a curve, and a curve that is too steep at 0")
    show(*reports.integral_report("exp(x)", 0.0, 1.0, 64, style))
    show(*reports.integral_report("sqrt(x)", 0.0, 1.0, 64, style))
    steep = studies.square_root_orders()
    check(
        all(abs(order - 1.5) < 0.02 for order in steep.values()),
        "on exp the ratios are 4 and 16; on sqrt both rules fall to 2^1.5 = 2.83, whatever their order",
    )

    title("A rumour among capybaras")
    show(*reports.ode_report(problems.RUMOUR, 20, 1e-6, style))
    curves = [studies.ode_curve(method, largest=8) for method in ("euler", "rk4")]
    ratios = [curve.errors[-2] / curve.errors[-1] for curve in curves]
    check(
        abs(ratios[0] - 2) < 0.1 and abs(ratios[1] - 16) < 1.5,
        f"twice the steps divide the error by {ratios[0]:.1f} for Euler and by {ratios[1]:.1f} for rk4",
    )

    title("A nervous thermostat, and the learning rate of gradient descent")
    show(*reports.stiff_report(style))
    stiff = {row.steps: row.errors["euler"] for row in studies.stiff_table((45, 55))}
    shares = {row.share: row.gaps for row in studies.descent_as_euler((1.9, 2.1))}
    check(
        stiff[45] > 1
        and stiff[55] < 0.01
        and shares[1.9][-1] < shares[1.9][0]
        and shares[2.1][-1] > shares[2.1][0],
        "both explode on one side of h = 2 / (largest rate) and settle on the other",
    )

    title("Theory beside measurement, and where rounding takes over")
    lines, ok = reports.orders_report(style)
    show(*lines)
    check(ok, "every measured order agrees with the theory")

    if failures:
        print(style.red(f"{failures} of the checks failed."), file=out)
        return 1
    print(style.green(f"All {scenes} scenes checked."), file=out)
    return 0
