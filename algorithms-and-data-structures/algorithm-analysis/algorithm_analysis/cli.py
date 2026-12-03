"""The terminal interface: python -m algorithm_analysis [compare | fit | plot | figures | master | array | demo]."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from algorithm_analysis import amortized, measurements, reports
from algorithm_analysis.errors import AnalysisError
from algorithm_analysis.figures import figures
from algorithm_analysis.formatting import Style
from algorithm_analysis.master import Recurrence

PLOTS = Path("build/plots")


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="algorithm_analysis",
        description="What the analysis of algorithms predicts, next to what the sorting bench measured.",
        epilog="Without a command, it runs compare, fit and plot on the recorded measurements.",
    )
    parser.add_argument(
        "--no-color", action="store_true", help="turn the colours off (NO_COLOR too)"
    )
    parser.set_defaults(command="all", csv=measurements.RECORDED, folder=PLOTS)
    commands = parser.add_subparsers(metavar="COMMAND")

    def command(name: str, text: str, csv: bool = False) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        added.set_defaults(command=name)
        if csv:
            added.add_argument(
                "--csv",
                type=Path,
                default=measurements.RECORDED,
                metavar="FILE",
                help="another CSV file of the sorting bench",
            )
        return added

    command("compare", "the predicted comparisons next to the measured ones", csv=True)
    fit = command("fit", "the growth that fits each series best", csv=True)
    fit.add_argument(
        "--metric", choices=tuple(measurements.METRICS), default="comparisons"
    )
    plot = command("plot", "draw the charts as SVG files", csv=True)
    plot.add_argument("--folder", type=Path, default=PLOTS)
    command("figures", "print the numbers of the charts of the note", csv=True)

    solve = command("master", "solve T(n) = A T(n/B) + n^K lg^P n")
    solve.add_argument("a", type=int, metavar="A")
    solve.add_argument("b", type=int, metavar="B")
    solve.add_argument("k", type=float, metavar="K")
    solve.add_argument("p", type=float, nargs="?", default=0.0, metavar="P")

    array = command("array", "append to a dynamic array and add up the costs")
    array.add_argument("count", type=int, nargs="?", default=33, metavar="N")
    growth = array.add_mutually_exclusive_group()
    growth.add_argument(
        "--factor", type=float, help="multiply the capacity by this, instead of by 2"
    )
    growth.add_argument(
        "--step", type=int, help="add this many places, instead of doubling"
    )
    command("demo", "a scripted session that checks itself")
    return parser.parse_args(argv)


def growth_of(args: argparse.Namespace) -> amortized.Growth:
    if args.factor is not None:
        if not 1 < args.factor <= 16:
            raise AnalysisError("--factor has to be more than 1 and at most 16.")
        return amortized.by_factor(args.factor)
    if args.step is not None:
        if args.step < 1:
            raise AnalysisError("--step has to be 1 or more.")
        return amortized.by_step(args.step)
    return amortized.doubling


def plot_lines(args: argparse.Namespace) -> list[str]:
    from algorithm_analysis.plots import draw

    return [f"wrote {path.as_posix()}" for path in draw(args.csv, args.folder)]


def run(args: argparse.Namespace, out: TextIO, style: Style) -> int:
    ok = True
    match args.command:
        case "compare":
            lines, ok = reports.comparison_report(args.csv, style)
        case "fit":
            lines = reports.fit_report(args.csv, args.metric, style)
        case "plot":
            lines = plot_lines(args)
        case "figures":
            lines = []
            for figure in figures(measurements.read(args.csv)):
                lines += [f"{figure.name}:", *figure.mermaid()]
        case "master":
            lines = reports.master_report(
                Recurrence(args.a, args.b, args.k, args.p), style
            )
        case "array":
            lines = reports.array_report(args.count, growth_of(args), style)
        case "demo":
            from algorithm_analysis.demo import play

            return play(out, style)
        case _:
            lines, ok = reports.comparison_report(args.csv, style)
            lines += ["", *reports.fit_report(args.csv, "comparisons", style)]
            lines += ["", *plot_lines(args)]
    for line in lines:
        print(line, file=out)
    return 0 if ok else 1


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    try:
        return run(args, out, style)
    except AnalysisError as error:
        print(error, file=out)
        return 2
