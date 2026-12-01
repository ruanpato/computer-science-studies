"""The terminal interface: python -m regression datasets | compare | descent | path | scaling | timing |
plot | demo."""

import argparse
import os
import sys
from collections.abc import Sequence
from typing import TextIO

import numpy as np

from regression.data import DATASETS, Dataset, MissingDatasetError, load
from regression.descent import SCHEDULES, Schedule
from regression.experiments import (
    STOCHASTIC,
    RegularisationPath,
    batch_timing,
    compare,
    descent_curves,
    minimum,
    paths,
    prepare,
    scaling_experiment,
)

AGREEMENT = {"closed": 1e-8, "descent": 1e-6, "stochastic": 1e-2}


class Style:
    """ANSI colours, or none with --no-color, the NO_COLOR variable or an output that is not a terminal."""

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def _paint(self, code: str, text: str) -> str:
        return f"\033[{code}m{text}\033[0m" if self.enabled else text

    def bold(self, text: str) -> str:
        return self._paint("1", text)

    def green(self, text: str) -> str:
        return self._paint("32", text)

    def red(self, text: str) -> str:
        return self._paint("31", text)

    def dim(self, text: str) -> str:
        return self._paint("2", text)


def tolerance(solver: str) -> float:
    if "mini-batch" in solver or "stochastic" in solver:
        return AGREEMENT["stochastic"]
    if "descent" in solver and "coordinate" not in solver:
        return AGREEMENT["descent"]
    return AGREEMENT["closed"]


def dataset_lines(style: Style) -> list[str]:
    lines = [
        style.bold(f"{'Dataset':<14}{'Rows':>6}{'Features':>10}  {'Target':<22}About")
    ]
    for name in DATASETS:
        try:
            dataset = load(name)
        except MissingDatasetError:
            lines.append(
                f"{name:<14}{1503:>6}{5:>10}  {'sound pressure (dB)':<22}"
                + style.red(
                    "not fetched yet: uv run tools/fetch_dataset.py airfoil-self-noise"
                )
            )
            continue
        lines.append(
            f"{name:<14}{len(dataset.y):>6}{dataset.X.shape[1]:>10}  {dataset.target_name:<22}{dataset.about}"
        )
    lines += [
        "",
        "airfoil is the Airfoil Self-Noise dataset of the UCI Machine Learning Repository (CC BY 4.0),",
        "fetched into data/ by tools/fetch_dataset.py; the other two are invented and made from a seed.",
    ]
    return lines


def comparison_lines(
    dataset: Dataset, seed: int, ridge_alpha: float, lasso_alpha: float, style: Style
) -> list[str]:
    p = prepare(dataset, seed)
    rows = compare(p, ridge_alpha, lasso_alpha, seed)
    lines = [
        style.bold(
            f"{dataset.name}: {len(p.y_train)} training and {len(p.y_test)} test rows (seed {seed}), "
            f"standardised; ridge alpha {ridge_alpha:g}, lasso alpha {lasso_alpha:g}"
        ),
        style.bold(
            f"{'solver':<30}{'reference':<18}{'coef gap':>10}{'test RMSE':>11}{'sklearn':>10}"
            f"{'R2':>8}{'updates':>9}{'ms':>9}"
        ),
    ]
    for row in rows:
        gap = f"{row.coef_gap:>10.1e}"
        gap = (
            style.green(gap)
            if row.coef_gap <= tolerance(row.solver)
            else style.red(gap)
        )
        updates = "-" if row.iterations is None else str(row.iterations)
        lines.append(
            f"{row.solver:<30}{row.reference:<18}{gap}{row.rmse_ours:>11.4f}{row.rmse_reference:>10.4f}"
            f"{row.r2_ours:>8.4f}{updates:>9}{row.seconds * 1000:>9.1f}"
        )
    lasso_row = rows[-1]
    lines += [
        "",
        "coef gap: max |w - w_sklearn| / max |w_sklearn|. Green when within the tolerance of its kind:",
        "1e-8 for a closed form and coordinate descent, 1e-6 for batch descent, 1e-2 for the stochastic ones",
        "(100 epochs with one row, 300 with 32, inverse-time schedule and Polyak-Ruppert averaging).",
        f"Lasso set {lasso_row.zeros} of {dataset.X.shape[1]} coefficients to exactly 0.",
    ]
    return lines


def checkpoints(epochs: int) -> list[int]:
    marks = {0, 1, 2, 3, 5, epochs}
    k = 10
    while k < epochs:
        marks.update({k, 2 * k, 5 * k})
        k *= 10
    return sorted(m for m in marks if m <= epochs)


def bar(gap: float, best: float, width: int = 30) -> str:
    """Two # for each power of ten that J - J* stands above 1e-10 J*."""
    if gap <= 0:
        return ""
    return "#" * max(0, min(width, round(2 * (np.log10(gap / max(best, 1e-300)) + 10))))


def descent_lines(
    dataset: Dataset,
    seed: int,
    batch: int | None,
    schedule: Schedule,
    epochs: int,
    style: Style,
) -> list[str]:
    p = prepare(dataset, seed)
    n = len(p.y_train)
    batches = [n, 32, 1] if batch is None else [batch]
    curves = descent_curves(p.X_train, p.y_train, batches, epochs, schedule, seed)
    best = minimum(p.X_train, p.y_train)
    lines = [
        style.bold(
            f"{dataset.name}: J - J* after each epoch, standardised features (J* = {best:.6g} from the "
            "normal equation)"
        ),
        style.dim(
            "batch: step 1/L; smaller batches: "
            f"{schedule.kind} schedule"
            + (f", decay {schedule.decay:g}" if schedule.kind != "constant" else "")
        ),
        "",
    ]
    for curve in curves:
        lines.append(
            style.bold(
                f"{curve.label}: first rate {curve.eta0:.4g}, {curve.updates} updates, "
                f"{curve.seconds * 1000:.1f} ms"
            )
        )
        lines.append(
            style.dim(f"{'epoch':>7}{'J - J*':>12}  2 (log10((J - J*) / J*) + 10)")
        )
        for epoch in checkpoints(len(curve.gaps) - 1):
            gap = float(curve.gaps[epoch])
            lines.append(f"{epoch:>7}{gap:>12.3e}  {bar(gap, best)}".rstrip())
        lines.append("")
    return lines[:-1]


def path_lines(
    path: RegularisationPath, dataset: Dataset, style: Style, rows: int = 10
) -> list[str]:
    picks = np.unique(np.linspace(0, len(path.alphas) - 1, rows).round().astype(int))
    d = len(dataset.feature_names)
    lines = [
        style.bold(
            f"{path.kind.capitalize()} path on {dataset.name}: the coefficients of the standardised features"
        ),
        style.bold(f"{'alpha':>10}" + "".join(f"{f'x{j + 1}':>8}" for j in range(d))),
    ]
    for i in picks:
        cells = "".join(
            f"{'.':>8}" if value == 0 else f"{value:>8.2f}" for value in path.coefs[i]
        )
        lines.append(f"{path.alphas[i]:>10.4g}{cells}")
    lines.append("")
    lines += [f"x{j + 1}: {name}" for j, name in enumerate(dataset.feature_names)]
    if path.kind == "lasso":
        lines.append(". is exactly 0: the coordinate's soft threshold switched it off.")
    return lines


def scaling_lines(
    dataset: Dataset, seed: int, max_iterations: int, style: Style
) -> list[str]:
    rows = scaling_experiment(dataset, seed, max_iterations)
    lines = [
        style.bold(
            f"{dataset.name}: batch descent with step 1/L until J - J* <= 1e-6 J*, by how the features are scaled"
        ),
        style.bold(
            f"{'scaling':<10}{'largest':>12}{'smallest':>12}{'kappa':>11}{'iterations':>12}"
        ),
    ]
    for row in rows:
        iterations = (
            style.green(f"{row.iterations:>12}")
            if row.reached
            else style.red(f"{'> ' + str(row.iterations):>12}")
        )
        lines.append(
            f"{row.scaling:<10}{row.largest:>12.4g}{row.smallest:>12.4g}{row.kappa:>11.3g}{iterations}"
        )
    lines += [
        "",
        "largest, smallest: eigenvalues of the Hessian [X 1]^T [X 1] / n, by the power method and by inverse",
        "iteration with shift 0 (mathematics-for-computing/linear-algebra). The error of descent shrinks by",
        "about 1 - 1/kappa per step, so the iterations grow with kappa.",
    ]
    unreached = [row for row in rows if not row.reached]
    for row in unreached:
        lines.append(
            f"With scaling {row.scaling}, J - J* was still {row.gap:.3g} J* after {row.iterations} iterations."
        )
    return lines


def timing_lines(
    dataset: Dataset, seed: int, batches: list[int], style: Style
) -> list[str]:
    p = prepare(dataset, seed)
    rows = batch_timing(p, batches, seed=seed)
    lines = [
        style.bold(
            f"{dataset.name}: time until J - J* <= 1e-3 J* by batch size ({len(p.y_train)} training rows, "
            f"one run each)"
        ),
        style.bold(
            f"{'batch':>7}{'first rate':>12}{'epochs':>8}{'updates':>9}{'ms':>10}"
        ),
    ]
    for row in rows:
        ms = f"{row.seconds * 1000:>10.1f}"
        lines.append(
            f"{row.batch:>7}{row.eta0:>12.4g}{row.epochs:>8}{row.updates:>9}"
            + (ms if row.reached else style.red(f"{'not reached':>10}"))
        )
    lines += [
        "",
        "Each update costs a NumPy call; with one row per update the cost is the Python loop, not the",
        "arithmetic. The times change from run to run and machine to machine.",
    ]
    return lines


def batch_sizes(text: str) -> list[int]:
    sizes = []
    for part in text.split(","):
        part = part.strip()
        if part == "all":
            sizes.append(10**9)
        elif part.isdigit() and int(part) > 0:
            sizes.append(int(part))
        else:
            raise argparse.ArgumentTypeError(
                f"batch sizes are whole numbers above 0 or 'all', separated by commas, not {part!r}"
            )
    return sizes


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m regression",
        description="Linear regression by the normal equation, gradient descent and coordinate descent, "
        "with Ridge and Lasso, compared with scikit-learn.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("datasets", help="the three datasets")

    def common(command: argparse.ArgumentParser, default: str) -> None:
        command.add_argument(
            "--dataset",
            default=default,
            choices=list(DATASETS),
            help=f"default {default}",
        )
        command.add_argument(
            "--seed", type=int, default=2026, help="seed of the split, default 2026"
        )

    compare_command = commands.add_parser(
        "compare", help="every solver against scikit-learn"
    )
    common(compare_command, "ice-cream")
    compare_command.add_argument(
        "--ridge-alpha", type=float, default=10.0, help="default 10"
    )
    compare_command.add_argument(
        "--lasso-alpha", type=float, default=1.0, help="default 1"
    )

    descent_command = commands.add_parser(
        "descent",
        help="J - J* epoch by epoch for batch, mini-batch and stochastic descent",
    )
    common(descent_command, "ice-cream")
    descent_command.add_argument(
        "--batch", type=int, help="one batch size instead of the whole batch, 32 and 1"
    )
    descent_command.add_argument(
        "--schedule", default="inverse", choices=SCHEDULES, help="default inverse"
    )
    descent_command.add_argument(
        "--eta0", type=float, help="first learning rate; default from L"
    )
    descent_command.add_argument(
        "--decay",
        type=float,
        default=STOCHASTIC.decay,
        help=f"epochs for the inverse schedule, factor per epoch for the exponential; default {STOCHASTIC.decay:g}",
    )
    descent_command.add_argument("--epochs", type=int, default=50, help="default 50")

    path_command = commands.add_parser(
        "path", help="the regularisation path of Ridge or Lasso"
    )
    common(path_command, "pumpkin-fair")
    path_command.add_argument(
        "--kind", default="lasso", choices=["lasso", "ridge"], help="default lasso"
    )

    scaling_command = commands.add_parser(
        "scaling", help="raw, min-max and standardised features"
    )
    common(scaling_command, "airfoil")
    scaling_command.add_argument(
        "--max-iterations", type=int, default=20_000, help="default 20000"
    )

    timing_command = commands.add_parser("timing", help="the time of each batch size")
    common(timing_command, "airfoil")
    timing_command.add_argument(
        "--batches",
        type=batch_sizes,
        default=[1, 8, 32, 128, 10**9],
        help="default 1,8,32,128,all",
    )

    plot_command = commands.add_parser(
        "plot", help="write the SVG charts, with matplotlib"
    )
    plot_command.add_argument(
        "--seed", type=int, default=2026, help="seed of the splits, default 2026"
    )
    plot_command.add_argument(
        "--out", default="build/plots", help="default build/plots"
    )

    commands.add_parser("demo", help="a scripted session that checks each step")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        return dispatch(args, out, style)
    except MissingDatasetError as error:
        print(f"{error}", file=out)
        return 3
    except ImportError as error:
        package = (error.name or "").split(".")[0]
        if package in ("sklearn", "matplotlib"):
            print(
                f"This command needs {'scikit-learn' if package == 'sklearn' else 'matplotlib'}. Install it "
                f"with 'pip install {'scikit-learn' if package == 'sklearn' else 'matplotlib'}', or run the "
                "command in the container.",
                file=out,
            )
            return 3
        raise


def dispatch(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    if args.command == "demo":
        from regression.demo import play

        return play(out, style)
    if args.command == "datasets":
        lines = dataset_lines(style)
    elif args.command == "plot":
        from regression.plots import write_plots

        written, notes = write_plots(args.out, args.seed)
        lines = [f"wrote {path}" for path in written] + notes
    elif args.command == "compare":
        if args.ridge_alpha <= 0 or args.lasso_alpha <= 0:
            print(
                f"--ridge-alpha and --lasso-alpha must be above 0, not {args.ridge_alpha:g} and "
                f"{args.lasso_alpha:g}; for no penalty, read the rows of the normal equation.",
                file=out,
            )
            return 2
        lines = comparison_lines(
            load(args.dataset), args.seed, args.ridge_alpha, args.lasso_alpha, style
        )
    elif args.command == "descent":
        try:
            schedule = Schedule(args.schedule, args.eta0, args.decay)
        except ValueError as error:
            print(f"{error}.", file=out)
            return 2
        if args.epochs < 1 or (args.batch is not None and args.batch < 1):
            print("--epochs and --batch must be at least 1.", file=out)
            return 2
        dataset = load(args.dataset)
        batch = None if args.batch is None else min(args.batch, len(dataset.y))
        lines = descent_lines(dataset, args.seed, batch, schedule, args.epochs, style)
    elif args.command == "path":
        dataset = load(args.dataset)
        ridge_path, lasso_path = paths(prepare(dataset, args.seed))
        lines = path_lines(
            lasso_path if args.kind == "lasso" else ridge_path, dataset, style
        )
    elif args.command == "scaling":
        if args.max_iterations < 1:
            print("--max-iterations must be at least 1.", file=out)
            return 2
        lines = scaling_lines(load(args.dataset), args.seed, args.max_iterations, style)
    else:
        lines = timing_lines(load(args.dataset), args.seed, args.batches, style)
    print("\n".join(lines), file=out)
    return 0
