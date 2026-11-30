"""The terminal interface: python -m beta_binomial update | coverage | plot | demo."""

import argparse
import os
import sys
from collections.abc import Sequence
from typing import TextIO

from beta_binomial.beta import (
    Beta,
    predictive,
    predictive_mean,
    predictive_variance,
    update,
)
from beta_binomial.coverage import METHODS, coverage_curve, standard_error
from beta_binomial.intervals import (
    Interval,
    clopper_pearson,
    equal_tailed,
    highest_density,
    wald,
    wilson,
)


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


def describe(beta: Beta) -> str:
    return f"Beta({beta.a:g}, {beta.b:g})"


def all_intervals(
    prior: Beta, successes: int, trials: int, level: float
) -> list[Interval]:
    posterior = update(prior, successes, trials)
    intervals = [equal_tailed(posterior, level)]
    try:
        intervals.append(highest_density(posterior, level))
    except ValueError:
        pass
    intervals += [
        wald(successes, trials, level),
        wilson(successes, trials, level),
        clopper_pearson(successes, trials, level),
    ]
    return intervals


def interval_table(intervals: list[Interval], level: float, style: Style) -> list[str]:
    lines = [
        style.bold(
            f"{f'Interval ({level:.0%})':<26}{'lower':>11}{'upper':>11}{'width':>11}"
        )
    ]
    for interval in intervals:
        kind = (
            "credible"
            if interval.name in ("equal-tailed", "highest-density")
            else "confidence"
        )
        name = f"{interval.name} {kind}"
        lines.append(
            f"{name:<26}{interval.lower:>11.6f}{interval.upper:>11.6f}{interval.width:>11.6f}"
        )
    return lines


def bar(value: float, largest: float, width: int = 30) -> str:
    return "#" * round(value / largest * width) if largest > 0 else ""


def report(
    prior: Beta, successes: int, trials: int, level: float, future: int, style: Style
) -> list[str]:
    """The update of the prior by the data, the intervals and, for future > 0, the posterior predictive."""
    posterior = update(prior, successes, trials)
    mode = "none" if posterior.mode is None else f"{posterior.mode:.6f}"
    lines = [
        f"{style.bold(f'{"Prior":<11}')}{describe(prior):<20}mean {prior.mean:.6f}",
        f"{style.bold(f'{"Data":<11}')}{successes} successes in {trials} trials",
        (
            f"{style.bold(f'{"Posterior":<11}')}{describe(posterior):<20}"
            f"mean {posterior.mean:.6f}  mode {mode}  sd {posterior.sd:.6f}"
        ),
        "",
        *interval_table(all_intervals(prior, successes, trials, level), level, style),
    ]
    if future > 0:
        pmf = predictive(posterior, future)
        largest = max(pmf)
        lines += [
            "",
            style.bold(
                f"Successes in the next {future} trials (posterior predictive, Beta-Binomial)"
            ),
            (
                f"mean {predictive_mean(posterior, future):.4f}, "
                f"variance {predictive_variance(posterior, future):.4f}"
            ),
        ]
        digits = len(str(future))
        lines += [
            f"{k:>{digits}} {value:9.6f} {bar(value, largest)}"
            for k, value in enumerate(pmf)
        ]
    return lines


def coverage_report(
    trials: int, level: float, draws: int, seed: int, points: int, style: Style
) -> list[str]:
    """Exact and simulated coverage of each method for p on a grid, with the mean over the grid."""
    ps = [round((i + 1) / (points + 1), 6) for i in range(points)]
    rows = coverage_curve(trials, ps, level, draws, seed)
    names = list(METHODS)
    lines = [
        style.bold(
            f"Coverage of the {level:.0%} intervals for n = {trials}: exact (simulated, {draws} draws)"
        ),
        style.bold(f"{'p':>6}" + "".join(f"{name:>19}" for name in names)),
    ]
    for row in rows:
        cells = []
        for name in names:
            text = f"{row.exact[name]:.4f} ({row.simulated[name]:.3f})"
            cell = f"{text:>19}"
            cells.append(style.red(cell) if row.exact[name] < level - 0.01 else cell)
        lines.append(f"{row.p:>6.3f}" + "".join(cells))
    means = {name: sum(row.exact[name] for row in rows) / len(rows) for name in names}
    lines.append(
        style.bold(f"{'mean':>6}" + "".join(f"{means[name]:>19.4f}" for name in names))
    )
    worst = max(
        abs(row.simulated[name] - row.exact[name])
        / max(standard_error(row.exact[name], draws), 1e-12)
        for row in rows
        for name in names
    )
    lines += [
        "",
        (
            f"Red: more than one percentage point below {level:.0%}. Seed {seed}; the largest gap between a "
            f"simulated and an exact coverage is {worst:.1f} standard errors."
        ),
    ]
    return lines


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m beta_binomial",
        description="Bayesian updating of a binomial proportion with a Beta prior, "
        "against frequentist confidence intervals.",
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)

    def data(command: argparse.ArgumentParser) -> None:
        command.add_argument(
            "--prior",
            nargs=2,
            type=float,
            default=[1.0, 1.0],
            metavar=("A", "B"),
            help="Beta(a, b), default 1 1",
        )
        command.add_argument(
            "--successes", "-x", type=int, required=True, help="successes observed"
        )
        command.add_argument(
            "--trials", "-n", type=int, required=True, help="trials observed"
        )
        command.add_argument(
            "--level", type=float, default=0.95, help="interval level, default 0.95"
        )

    update_command = commands.add_parser(
        "update", help="the posterior, its intervals and the predictive"
    )
    data(update_command)
    update_command.add_argument(
        "--future", type=int, default=0, help="trials to predict, default none"
    )

    coverage_command = commands.add_parser(
        "coverage", help="the coverage of the intervals for small n"
    )
    coverage_command.add_argument(
        "--trials", "-n", type=int, default=10, help="trials, default 10"
    )
    coverage_command.add_argument(
        "--level", type=float, default=0.95, help="interval level, default 0.95"
    )
    coverage_command.add_argument(
        "--draws", type=int, default=2000, help="draws for each p, default 2000"
    )
    coverage_command.add_argument(
        "--seed", type=int, default=2026, help="seed of the draws, default 2026"
    )
    coverage_command.add_argument(
        "--points", type=int, default=9, help="values of p, default 9"
    )

    plot_command = commands.add_parser(
        "plot", help="write the SVG charts, with matplotlib"
    )
    data(plot_command)
    plot_command.add_argument(
        "--out", default="build/plots", help="folder of the charts, default build/plots"
    )
    plot_command.add_argument(
        "--coverage-trials", type=int, default=10, help="n of the coverage chart"
    )

    commands.add_parser("demo", help="a scripted session that checks each step")
    return parser.parse_args(argv)


def check_data(successes: int, trials: int, level: float) -> str | None:
    if trials < 1:
        return f"--trials must be at least 1, not {trials}."
    if not 0 <= successes <= trials:
        return f"--successes must be from 0 to --trials ({trials}), not {successes}."
    if not 0 < level < 1:
        return f"--level must be between 0 and 1, such as 0.95, not {level}."
    return None


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from beta_binomial.demo import play

        return play(out, style)
    if args.command == "coverage":
        if (
            args.trials < 1
            or args.draws < 1
            or args.points < 1
            or not 0 < args.level < 1
        ):
            print(
                "--trials, --draws and --points must be at least 1, and --level between 0 and 1.",
                file=out,
            )
            return 2
        lines = coverage_report(
            args.trials, args.level, args.draws, args.seed, args.points, style
        )
        print("\n".join(lines), file=out)
        return 0
    try:
        prior = Beta(*args.prior)
    except ValueError:
        print(
            f"--prior needs two positive numbers a and b, such as 1 1, not {args.prior}.",
            file=out,
        )
        return 2
    problem = check_data(args.successes, args.trials, args.level)
    if problem:
        print(problem, file=out)
        return 2
    if args.command == "update":
        if args.future < 0:
            print(f"--future must be 0 or more, not {args.future}.", file=out)
            return 2
        print(
            "\n".join(
                report(
                    prior, args.successes, args.trials, args.level, args.future, style
                )
            ),
            file=out,
        )
        return 0
    try:
        from beta_binomial.plots import write_plots
    except ImportError:
        print(
            "The charts need matplotlib, which is not installed. "
            "Install it with 'pip install matplotlib', or run the command in the container.",
            file=out,
        )
        return 3
    for path in write_plots(
        prior, args.successes, args.trials, args.level, args.coverage_trials, args.out
    ):
        print(f"wrote {path}", file=out)
    return 0
