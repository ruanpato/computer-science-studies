"""The terminal interface: python -m comparison."""

import argparse
import os
import sys
from collections.abc import Sequence
from fractions import Fraction
from pathlib import Path
from typing import TextIO

from comparison import report
from comparison.experiment import Experiment, load
from comparison.text import Style
from comparison.wilcoxon import ZEROS

EXAMPLES = """examples:
  python -m comparison ranks
  python -m comparison pair annealing memetic
  python -m comparison boxes uniform-200-121
  python -m comparison signs -4 -1 3 -6 -2 -5
  python -m comparison pitfall --spread 0.5 --runs 1 15
"""


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m comparison",
        description="Compares the search heuristics of travelling-salesman by the runs stored in experiment/.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, text: str) -> argparse.ArgumentParser:
        return commands.add_parser(name, help=text, description=text)

    command("plan", "the experiment and the rules of its analysis")
    command("ranks", "the mean rank of each technique, and Friedman's test")
    command("pairs", "every pair, by Wilcoxon's test with Holm's correction")
    pair = command("pair", "one pair, instance by instance")
    pair.add_argument("one")
    pair.add_argument("other")
    command("diagram", "the mean ranks on a line, with the groups")
    boxes = command("boxes", "the distribution of the costs, as box plots")
    boxes.add_argument(
        "instance",
        nargs="?",
        help="its runs; without it, the medians of every instance",
    )
    curves = command("curves", "the best tour after each part of the budget")
    curves.add_argument("instance", nargs="?", help="one of the two that have curves")
    command("choices", "the conclusions with one choice of the analysis changed")
    signs = command("signs", "Wilcoxon's test for differences that you type")
    signs.add_argument("values", nargs="+", metavar="difference")
    signs.add_argument("--zeros", choices=ZEROS, default="pratt", help="default pratt")
    pitfall = command("pitfall", "a simulation of runs that are taken for pairs")
    pitfall.add_argument("--instances", type=int, default=24, help="default 24")
    pitfall.add_argument(
        "--runs", type=int, nargs="+", default=[1, 5, 15, 50], help="default 1 5 15 50"
    )
    pitfall.add_argument(
        "--spread",
        type=float,
        default=1.0,
        help="how much the instances differ, in standard deviations of a run, default 1",
    )
    pitfall.add_argument("--repeats", type=int, default=4000, help="default 4000")
    pitfall.add_argument("--seed", type=int, default=2026, help="default 2026")
    plot = command("plot", "write the SVG charts, with matplotlib")
    plot.add_argument("--out", default="build/plots", help="default build/plots")
    command("demo", "a scripted session that checks each scene")

    # A negative number is a value here, and not an option.
    given = list(argv)
    if "signs" in given:
        place = given.index("signs") + 1
        options = [a for a in given[place:] if a.startswith("--") or a in ZEROS]
        values = [a for a in given[place:] if a not in options]
        if values:
            given = [*given[:place], *options, "--", *values]
    return parser.parse_args(given)


def number(text: str) -> Fraction:
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError):
        raise ValueError(
            f"a difference is a number such as -4 or 2.5, not {text}"
        ) from None


def check_pitfall(args: argparse.Namespace) -> None:
    ranges = {
        "instances": ([args.instances], 2, 200),
        "runs": (args.runs, 1, 200),
        "spread": ([args.spread], 0, 100),
        "repeats": ([args.repeats], 100, 100_000),
        "seed": ([args.seed], 0, 2**63),
    }
    for name, (values, low, high) in ranges.items():
        for value in values:
            if not low <= value <= high:
                raise ValueError(
                    f"--{name} must be between {low} and {high:,}, not {value}"
                )
    if args.instances * max(args.runs) > 2000:
        raise ValueError("that is more than 2,000 pairs; use fewer runs")
    if args.instances * max(args.runs) * args.repeats > 100_000_000:
        raise ValueError("that is too much work; use fewer repeats")


def lines_of(args: argparse.Namespace, style: Style) -> list[str]:
    if args.command == "signs":
        values = [number(text) for text in args.values]
        if len(values) > 100:
            raise ValueError("signs takes 100 differences at most")
        return report.signs_report(values, args.zeros, style)
    if args.command == "pitfall":
        check_pitfall(args)
        return report.pitfall_report(
            args.instances, args.runs, args.spread, args.repeats, args.seed, style
        )
    experiment = load()
    match args.command:
        case "plan":
            return report.plan_report(experiment, style)
        case "ranks":
            return report.ranks_report(experiment, style)
        case "pairs":
            return report.pairs_report(experiment, style)
        case "pair":
            for who in (args.one, args.other):
                check_technique(experiment, who)
            return report.pair_report(experiment, args.one, args.other, style)
        case "diagram":
            return report.diagram_report(experiment, style)
        case "boxes":
            return report.boxes_report(experiment, args.instance, style)
        case "curves":
            name = args.instance or experiment.plan.curves[0]
            return report.curves_report(experiment, name, style)
        case _:
            return report.choices_report(experiment, style)


def check_technique(experiment: Experiment, name: str) -> None:
    if name not in experiment.techniques:
        raise ValueError(
            f"there is no technique {name}; there are {', '.join(experiment.techniques)}"
        )


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from comparison.demo import play

        return play(out, style)
    try:
        if args.command == "plot":
            try:
                from comparison.plots import write_plots
            except ImportError:
                print(
                    "The charts need matplotlib, which is not installed. "
                    "Install it with 'pip install matplotlib', or run the command in the container.",
                    file=out,
                )
                return 3
            for path in write_plots(load(), Path(args.out)):
                print(f"wrote {path.as_posix()}", file=out)
            return 0
        print("\n".join(lines_of(args, style)), file=out)
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
    return 0
