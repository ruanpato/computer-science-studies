"""The terminal interface: python -m linear_algebra solve | lu | fit | eigen | conditioning | compare | timing
| demo."""

import argparse
import os
import sys
from collections.abc import Sequence
from typing import TextIO

import numpy as np

from linear_algebra.conditioning import (
    condition_number,
    digits_at_risk,
    error_bound,
    hilbert,
    hilbert_experiment,
    lauchli,
    norm_inf,
)
from linear_algebra.eigen import (
    EigenPair,
    inverse_iteration,
    power_method,
    symmetric_eigenpairs,
)
from linear_algebra.elimination import Step, gaussian_elimination
from linear_algebra.errors import LinearAlgebraError
from linear_algebra.formatting import (
    Style,
    difference,
    matrix_lines,
    number,
    vector_line,
)
from linear_algebra.least_squares import (
    evaluate_polynomial,
    fit_polynomial,
    lstsq_normal,
    lstsq_qr,
)
from linear_algebra.lu import lu_decompose
from linear_algebra.matrix_file import MatrixFile, MatrixFileError, read_matrix_file

AGREEMENT = 1e-12


def relative(got: np.ndarray | float, want: np.ndarray | float) -> float:
    got, want = np.asarray(got, dtype=float), np.asarray(want, dtype=float)
    return float(np.max(np.abs(got - want)) / max(float(np.max(np.abs(want))), 1e-300))


def check_line(style: Style, value: float, text: str, below: float = AGREEMENT) -> str:
    mark = style.green("ok  ") if value <= below else style.red("off ")
    return f"{mark}{text}: {difference(value, below)}"


def header(data: MatrixFile, style: Style) -> list[str]:
    return [style.dim(line) for line in data.description] + (
        [""] if data.description else []
    )


def conditioning_lines(matrix: np.ndarray, style: Style) -> list[str]:
    kappa = condition_number(matrix)
    if not np.isfinite(kappa):
        return [style.red("kappa_1(A) is infinite: the matrix is singular.")]
    text = (
        f"kappa_1(A) = {kappa_text(kappa)}: up to about {max(digits_at_risk(kappa), 0):.1f} of the 16 "
        "significant digits can be lost."
    )
    return [style.yellow(text) if kappa > 1e6 else text]


def step_lines(steps: list[Step], style: Style) -> list[str]:
    lines = []
    for step in steps:
        lines.append(
            style.bold(f"Column {step.column + 1}: " + "; ".join(step.operations))
        )
        n = step.augmented.shape[0]
        lines += matrix_lines(step.augmented[:, :n], step.augmented[:, n:])
    return lines


def solve_report(
    data: MatrixFile, method: str, pivoting: str, steps: bool, style: Style
) -> list[str]:
    """Solve A x = b by elimination or LU, with the residual, NumPy's answer and the condition number."""
    if data.right_side is None:
        raise LinearAlgebraError(
            "solve needs a right side: end each row of the file with '| b_i'."
        )
    a, b = data.matrix, data.right_side
    lines = header(data, style) + [style.bold("A | b")] + matrix_lines(a, b) + [""]
    trace: list[Step] = []
    if method == "lu":
        x = lu_decompose(a).solve(b)
    else:
        x = gaussian_elimination(a, b, pivoting, trace if steps else None)
    if steps and method == "elimination":
        title = "with partial pivoting" if pivoting == "partial" else "without pivoting"
        lines += [style.bold(f"Elimination {title}")] + step_lines(trace, style) + [""]
    label = "elimination" if method == "elimination" else "LU"
    if b.ndim == 1:
        lines += [style.bold(f"Solution by {label}")]
        lines += [f"  x_{i + 1} = {number(float(v))}" for i, v in enumerate(x)]
    else:
        lines += [style.bold(f"Solutions by {label}, one column per right side")]
        lines += matrix_lines(x, digits=6)
    residual = norm_inf(np.reshape(a @ x - b, (len(b), -1))) / max(
        norm_inf(a) * float(np.max(np.abs(x))), 1e-300
    )
    lines += [
        "",
        check_line(style, residual, "relative residual ||A x - b|| / (||A|| ||x||)"),
        check_line(
            style,
            relative(x, np.linalg.solve(a, b)),
            "relative difference from numpy.linalg.solve",
        ),
        *conditioning_lines(a, style),
    ]
    return lines


def lu_report(data: MatrixFile, style: Style) -> list[str]:
    """P A = L U, the determinant and the inverse, each checked against NumPy."""
    a = data.matrix
    factors = lu_decompose(a)
    lines = header(data, style) + [style.bold("A")] + matrix_lines(a) + [""]
    order = " ".join(str(p + 1) for p in factors.perm)
    lines += [
        style.bold(
            f"P A = L U, with {factors.swaps} row swaps; the rows of A in the order {order}"
        ),
        "L",
        *matrix_lines(factors.lower),
        "U",
        *matrix_lines(factors.upper),
        "",
        f"det A = (-1)^{factors.swaps} * (product of the diagonal of U) = {number(factors.determinant())}",
    ]
    checks = [
        check_line(
            style,
            relative(factors.lower @ factors.upper, a[factors.perm]),
            "L U against P A",
        ),
        check_line(
            style,
            abs(factors.determinant() - np.linalg.det(a))
            / max(abs(np.linalg.det(a)), 1e-300),
            "determinant against numpy.linalg.det",
        ),
    ]
    if factors.determinant() != 0:
        inverse = factors.inverse()
        lines += ["", style.bold("A^-1, column by column from the same factors")]
        lines += matrix_lines(inverse, digits=6)
        checks += [
            check_line(
                style,
                relative(inverse, np.linalg.inv(a)),
                "inverse against numpy.linalg.inv",
            ),
            check_line(
                style, relative(a @ inverse, np.eye(len(a))), "A A^-1 against I"
            ),
        ]
    else:
        lines += [
            "",
            style.red(
                "U has a zero on its diagonal: A is singular and has no inverse."
            ),
        ]
    return lines + [""] + checks + conditioning_lines(a, style)


def fit_report(data: MatrixFile, degree: int, style: Style) -> list[str]:
    """A polynomial fitted to the points (t, y) by the normal equations and by QR, against NumPy."""
    if data.matrix.shape[1] != 2 or data.right_side is not None:
        raise LinearAlgebraError(
            "fit needs a file with two columns, t and y, one point per line, and no '|'."
        )
    t, y = data.matrix[:, 0], data.matrix[:, 1]
    if len(t) <= degree:
        raise LinearAlgebraError(
            f"a polynomial of degree {degree} needs at least {degree + 1} points, not {len(t)}."
        )
    by_qr = fit_polynomial(t, y, degree, "qr")
    want = np.linalg.lstsq(np.vander(t, degree + 1, increasing=True), y, rcond=None)[0]
    lines = header(data, style)
    lines.append(
        style.bold(
            f"{'coefficient':<12}{'normal eq.':>14}{'QR':>14}{'numpy.lstsq':>14}"
        )
    )
    try:
        by_normal: np.ndarray | None = fit_polynomial(t, y, degree, "normal")
    except LinearAlgebraError as error:
        by_normal = None
        lines.append(style.red(f"The normal equations failed: {error}"))
    for i in range(degree + 1):
        normal_text = "failed" if by_normal is None else number(float(by_normal[i]))
        lines.append(
            f"{f'c_{i} (t^{i})':<12}{normal_text:>14}{number(float(by_qr[i])):>14}"
            f"{number(float(want[i])):>14}"
        )
    fitted = evaluate_polynomial(by_qr, t)
    lines += ["", style.bold(f"{'t':>8}{'y':>12}{'fitted':>12}{'residual':>12}")]
    lines += [
        f"{number(ti, 2):>8}{number(yi, 4):>12}{number(fi, 4):>12}{number(yi - fi, 4):>12}"
        for ti, yi, fi in zip(t, y, fitted, strict=True)
    ]
    residual = float(np.sqrt(np.sum((y - fitted) ** 2)))
    spread = float(np.sum((y - np.mean(y)) ** 2))
    r2 = 1 - residual**2 / spread if spread > 0 else 1.0
    lines += [
        "",
        f"||y - fitted||_2 = {number(residual, 4)}, R^2 = {number(r2, 6)}",
        check_line(
            style, relative(by_qr, want), "QR against numpy.linalg.lstsq", 1e-10
        ),
    ]
    if by_normal is not None:
        lines.append(
            check_line(
                style,
                relative(by_normal, want),
                "normal equations against numpy.linalg.lstsq",
                1e-10,
            )
        )
    return lines


def history_lines(
    pair: EigenPair, want: float, style: Style, rows: int = 6
) -> list[str]:
    """The estimate of lambda and its error at the first iterations."""
    lines = [style.bold(f"{'iteration':>10}{'estimate':>16}{'error':>14}")]
    for k, value in enumerate(pair.history[:rows]):
        error = abs(value - want)
        text = f"{error:.1e}" if error > 1e-12 else "below 1e-12"
        lines.append(f"{k + 1:>10}{number(value, 9):>16}{text:>14}")
    if len(pair.history) > rows:
        lines.append(f"{'...':>10}")
    return lines


def kappa_text(kappa: float) -> str:
    return f"{kappa:.1f}" if kappa < 1e6 else f"{kappa:.3e}"


def eigen_report(
    data: MatrixFile, count: int | None, shift: float | None, style: Style
) -> list[str]:
    """The dominant eigenpair by the power method, several by deflation, or the one nearest a shift."""
    a = data.matrix
    values = np.linalg.eigvals(a)
    lines = header(data, style) + [style.bold("A")] + matrix_lines(a) + [""]
    if count is not None:
        pairs = symmetric_eigenpairs(a, count)
        reference, vectors = np.linalg.eigh(a)
        order = np.argsort(-np.abs(reference))
        lines.append(
            style.bold(f"The {count} eigenpairs of largest |lambda|, by deflation")
        )
        for index, pair in enumerate(pairs):
            want = vectors[:, order[index]]
            sign = 1.0 if want @ pair.vector >= 0 else -1.0
            lines += [
                (
                    f"  lambda_{index + 1} = {number(pair.value)}   "
                    f"v_{index + 1} = {vector_line(pair.vector)}   ({pair.iterations} iterations)"
                ),
                "  "
                + check_line(
                    style,
                    max(
                        relative(pair.value, reference[order[index]]),
                        relative(pair.vector, sign * want),
                    ),
                    "against numpy.linalg.eigh",
                    1e-8,
                ),
            ]
        return lines
    if shift is not None:
        pair = inverse_iteration(a, shift)
        title = f"Inverse iteration with shift {shift:g}: the eigenvalue closest to {shift:g}"
    else:
        pair = power_method(a)
        title = "Power method: the eigenvalue of largest absolute value"
    target = shift if shift is not None else 0.0
    nearest = (
        values[np.argmin(np.abs(values - target))]
        if shift is not None
        else values[np.argmax(np.abs(values))]
    )
    want = float(np.real(nearest))
    lines += [
        style.bold(title),
        f"  lambda = {number(pair.value)}",
        f"  v      = {vector_line(pair.vector)}",
        f"  {pair.iterations} iterations",
        "",
        *history_lines(pair, want, style),
        "",
        check_line(
            style,
            pair.residual / max(abs(pair.value), 1e-300),
            "||A v - lambda v|| / |lambda|",
            1e-9,
        ),
        check_line(
            style,
            relative(pair.value, want),
            "lambda against numpy.linalg.eigvals",
            1e-9,
        ),
    ]
    magnitudes = np.sort(np.abs(values))[::-1]
    if shift is None and len(magnitudes) > 1 and magnitudes[0] > 0:
        lines.append(
            f"|lambda_2 / lambda_1| = {magnitudes[1] / magnitudes[0]:.3f}: the error of v shrinks by about "
            "this factor at each iteration."
        )
    return lines


def conditioning_report(max_size: int, style: Style) -> list[str]:
    """The Hilbert matrices, whose error grows with kappa, and the Lauchli matrix, where the normal
    equations fail and QR does not."""
    rows = hilbert_experiment(list(range(2, max_size + 1)))
    lines = [
        style.bold(
            "Solving H_n x = H_n (1, ..., 1), whose solution is x = (1, ..., 1)"
        ),
        style.bold(
            f"{'n':>3}{'kappa_1(H_n)':>14}{'numpy cond':>12}{'digits lost':>13}"
            f"{'error LU':>11}{'error numpy':>13}{'n kappa eps':>13}"
        ),
    ]
    for row in rows:
        bound = error_bound(row.kappa, row.n)
        cells = (
            f"{row.n:>3}{row.kappa:>14.3e}{np.linalg.cond(hilbert(row.n), 1):>12.3e}"
            f"{digits_at_risk(row.kappa):>13.1f}{row.error_elimination:>11.1e}{row.error_numpy:>13.1e}"
            f"{bound:>13.1e}"
        )
        lines.append(style.red(cells) if row.error_elimination > 1e-3 else cells)
    lines += [
        "Each error is ||x - 1||_inf; a red row has an error above 1e-3, fewer than three correct digits.",
        "",
        style.bold(
            "The Lauchli matrix, A = [[1, 1], [e, 0], [0, e]] with e = 1e-8, and b = A (1, 1)"
        ),
    ]
    a = lauchli(1e-8)
    b = a @ np.ones(2)
    lines.append(f"  QR:               x = {vector_line(lstsq_qr(a, b), 9)}")
    try:
        lines.append(f"  normal equations: x = {vector_line(lstsq_normal(a, b), 9)}")
    except LinearAlgebraError as error:
        lines.append(style.red(f"  normal equations: failed, {error}"))
    lines.append(
        "  In A^T A the 1 + e^2 = 1 + 1e-16 rounds to 1, so A^T A is singular in floating point."
    )
    return lines


def compare_report(
    sizes: list[int], trials: int, seed: int, style: Style
) -> tuple[list[str], bool]:
    from linear_algebra.compare import compare_with_numpy

    results = compare_with_numpy(sizes, trials, seed)
    tolerance = 1e-9
    lines = [
        style.bold(
            f"The largest relative difference from NumPy over {trials} random matrices of each size, "
            f"seed {seed}"
        ),
        style.bold(
            f"{'routine':<22}{'reference':<30}"
            + "".join(f"{f'n = {n}':>11}" for n in sizes)
        ),
    ]
    passed = True
    for result in results:
        cells = []
        for n in sizes:
            value = result.worst[n]
            cell = f"{value:>11.1e}"
            if value > tolerance:
                passed = False
                cell = style.red(cell)
            cells.append(cell)
        lines.append(
            f"{result.routine.name:<22}{result.routine.reference:<30}" + "".join(cells)
        )
    verdict = (
        style.green(f"Every difference is below {tolerance:.0e}.")
        if passed
        else style.red(f"A difference is above {tolerance:.0e}.")
    )
    return lines + ["", verdict], passed


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m linear_algebra",
        description="Gaussian elimination, LU, least squares and the power method from scratch, each "
        "checked against NumPy. The examples/ folder holds matrices to try.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    solve = commands.add_parser("solve", help="solve A x = b from a file 'A | b'")
    solve.add_argument(
        "file", help="a matrix file with a right side, such as examples/potion-shop.txt"
    )
    solve.add_argument("--method", choices=["elimination", "lu"], default="elimination")
    solve.add_argument(
        "--steps", action="store_true", help="print each stage of the elimination"
    )
    solve.add_argument(
        "--no-pivoting",
        action="store_true",
        help="take the pivots as they come, without row swaps",
    )

    lu = commands.add_parser("lu", help="P A = L U, the determinant and the inverse")
    lu.add_argument(
        "file", help="a square matrix file, such as examples/goblin-vault.txt"
    )

    fit = commands.add_parser(
        "fit", help="fit a polynomial to points (t, y) by least squares"
    )
    fit.add_argument(
        "file", help="a file of two columns t y, such as examples/snail-race.txt"
    )
    fit.add_argument(
        "--degree", type=int, default=1, help="degree of the polynomial, default 1"
    )

    eigen = commands.add_parser("eigen", help="eigenvalues by the power method")
    eigen.add_argument(
        "file", help="a square matrix file, such as examples/cat-gossip.txt"
    )
    choice = eigen.add_mutually_exclusive_group()
    choice.add_argument(
        "--count", type=int, help="this many eigenpairs by deflation (symmetric A)"
    )
    choice.add_argument(
        "--shift", type=float, help="the eigenvalue closest to this number"
    )

    conditioning = commands.add_parser(
        "conditioning", help="Hilbert and Lauchli matrices"
    )
    conditioning.add_argument(
        "--max-size", type=int, default=12, help="largest n, default 12"
    )
    conditioning.add_argument(
        "--plot", metavar="DIR", help="also write an SVG chart to this folder"
    )

    compare = commands.add_parser(
        "compare", help="every routine against NumPy on random matrices"
    )
    compare.add_argument("--sizes", type=int, nargs="+", default=[3, 10, 50])
    compare.add_argument(
        "--trials", type=int, default=10, help="matrices of each size, default 10"
    )
    compare.add_argument(
        "--seed", type=int, default=2026, help="seed of the matrices, default 2026"
    )

    timing = commands.add_parser("timing", help="time against NumPy as the size grows")
    timing.add_argument("--sizes", type=int, nargs="+", default=[25, 50, 100, 200, 400])
    timing.add_argument(
        "--repeat", type=int, default=3, help="runs of each, the best counts"
    )
    timing.add_argument(
        "--plot", metavar="DIR", help="also write an SVG chart to this folder"
    )

    commands.add_parser("demo", help="a scripted session that checks each step")
    return parser.parse_args(argv)


def run(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    if args.command == "demo":
        from linear_algebra.demo import play

        return play(out, style)
    if args.command == "compare":
        if min(args.sizes) < 1 or args.trials < 1:
            print("--sizes and --trials must be at least 1.", file=out)
            return 2
        lines, passed = compare_report(args.sizes, args.trials, args.seed, style)
        print("\n".join(lines), file=out)
        return 0 if passed else 1
    if args.command == "timing":
        if min(args.sizes) < 1 or args.repeat < 1:
            print("--sizes and --repeat must be at least 1.", file=out)
            return 2
        from linear_algebra.timing import time_solvers, timing_lines

        rows = time_solvers(args.sizes, args.repeat)
        print("\n".join(timing_lines(rows, style)), file=out)
        if args.plot:
            return plot(out, "timing", rows, args.plot)
        return 0
    if args.command == "conditioning":
        if not 2 <= args.max_size <= 14:
            print(
                "--max-size must be from 2 to 14; past 14 the table says nothing new.",
                file=out,
            )
            return 2
        print("\n".join(conditioning_report(args.max_size, style)), file=out)
        if args.plot:
            rows = hilbert_experiment(list(range(2, args.max_size + 1)))
            return plot(out, "conditioning", rows, args.plot)
        return 0
    data = read_matrix_file(args.file)
    if args.command == "solve":
        pivoting = "none" if args.no_pivoting else "partial"
        lines = solve_report(data, args.method, pivoting, args.steps, style)
    elif args.command == "lu":
        lines = lu_report(data, style)
    elif args.command == "fit":
        if args.degree < 0:
            print(f"--degree must be 0 or more, not {args.degree}.", file=out)
            return 2
        lines = fit_report(data, args.degree, style)
    else:
        lines = eigen_report(data, args.count, args.shift, style)
    print("\n".join(lines), file=out)
    return 0


def plot(out: TextIO, kind: str, rows: list, folder: str) -> int:
    try:
        from linear_algebra.plots import conditioning_chart, timing_chart
    except ImportError:
        print(
            "The charts need matplotlib, which is not installed. Install it with "
            "'pip install matplotlib', or run the command in the container.",
            file=out,
        )
        return 3
    chart = timing_chart if kind == "timing" else conditioning_chart
    print(f"wrote {chart(rows, folder)}", file=out)
    return 0


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        return run(args, out, style)
    except MatrixFileError as error:
        print(f"Cannot read the matrix: {error}", file=out)
        return 2
    except LinearAlgebraError as error:
        print(f"Cannot do it: {error}", file=out)
        return 1
