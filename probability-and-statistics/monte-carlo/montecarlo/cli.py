"""The terminal interface: python -m montecarlo."""

import argparse
import math
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

import numpy as np

from markov.render import Style
from montecarlo import estimate, limit, report, testing
from montecarlo.distributions import Distribution, Exponential, Normal, Poisson
from montecarlo.intervals import check_level

EXAMPLES = """examples:
  python -m montecarlo draw poisson --mean 3.2
  python -m montecarlo limit exponential --sizes 1 5 30 200
  python -m montecarlo estimate pastel
  python -m montecarlo proportion --sizes 20 100 --p 0.02 0.5
  python -m montecarlo fan --size 8 --seed 3
  python -m montecarlo power --shifts 0.2 0.5 --sizes 10 30
  python -m montecarlo sample 112 118 109 121 115 --claim 120 --sides less
"""
# Grams of ten pasteis of a stall that promises 120.
PASTEIS = (112, 118, 109, 121, 115, 117, 108, 124, 114, 116)
CASES = ((20, 0.5), (20, 0.1), (20, 0.02), (100, 0.02), (1000, 0.002), (1000, 0.5))
DATA: dict[str, Distribution] = {"normal": Normal(), "exponential": Exponential()}
COUNTS = (100, 1000, 10_000, 100_000)


def chosen(args: argparse.Namespace) -> Distribution:
    """The distribution of the command draw, with its parameters."""
    if args.name == "poisson":
        return Poisson(3.2 if args.mean is None else args.mean)
    if args.name == "normal":
        mean = 120.0 if args.mean is None else args.mean
        return Normal(mean, 8.0 if args.sd is None else args.sd)
    if args.mean is not None:
        raise ValueError("the mean of an exponential is 1 over its rate; use --rate")
    return Exponential(0.5 if args.rate is None else args.rate)


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m montecarlo",
        description="Distributions, the central limit theorem, intervals and tests, checked by simulation.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, text: str, repeats: int = 0) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        added.add_argument("--seed", type=int, default=2026, help="default 2026")
        if repeats:
            added.add_argument(
                "--repeats",
                type=int,
                default=repeats,
                help=f"samples of each kind, default {repeats}",
            )
        return added

    def whole(added: argparse.ArgumentParser, flag: str, values: Sequence[int]) -> None:
        shown = " ".join(map(str, values))
        added.add_argument(
            flag, type=int, nargs="+", default=list(values), help=f"default {shown}"
        )

    def data(added: argparse.ArgumentParser) -> None:
        added.add_argument(
            "data",
            nargs="?",
            choices=DATA,
            default="normal",
            help="what the samples are drawn from, default normal",
        )

    def level(added: argparse.ArgumentParser) -> None:
        added.add_argument("--level", type=float, default=0.95, help="default 0.95")

    def alpha(added: argparse.ArgumentParser) -> None:
        added.add_argument("--alpha", type=float, default=0.05, help="default 0.05")

    draw = command("draw", "draws of a distribution, beside its formula")
    draw.add_argument(
        "name",
        nargs="?",
        choices=("poisson", "normal", "exponential"),
        default="poisson",
    )
    draw.add_argument("--draws", type=int, default=20_000, help="default 20000")
    draw.add_argument("--mean", type=float, help="of the Poisson or of the normal")
    draw.add_argument("--sd", type=float, help="standard deviation of the normal")
    draw.add_argument("--rate", type=float, help="of the exponential")

    clt = command("limit", "the means of larger and larger samples", 20_000)
    clt.add_argument("source", nargs="?", choices=limit.SOURCES, default="exponential")
    whole(clt, "--sizes", (1, 2, 5, 30, 200))

    area = command("estimate", "a number found by throwing points, and its error")
    area.add_argument("problem", nargs="?", choices=estimate.PROBLEMS, default="pi")
    whole(area, "--counts", COUNTS)
    area.add_argument("--runs", type=int, default=40, help="default 40")

    race = command("race", "four ways to spend the same evaluations of a function")
    race.add_argument("--points", type=int, default=100, help="default 100")
    race.add_argument("--runs", type=int, default=5000, help="default 5000")

    mean = command("mean", "how often the intervals for a mean hold it", 20_000)
    data(mean)
    whole(mean, "--sizes", (5, 10, 30, 100))
    level(mean)

    share = command("proportion", "the same for a proportion", 20_000)
    whole(share, "--sizes", ())
    share.add_argument(
        "--p", type=float, nargs="+", default=[], help="true proportions"
    )
    level(share)

    fan = command("fan", "some samples with their intervals, drawn")
    data(fan)
    fan.add_argument("--size", type=int, default=8, help="of each sample, default 8")
    fan.add_argument("--count", type=int, default=30, help="of samples, default 30")
    level(fan)

    boot = command("bootstrap", "intervals that resample the data", 2000)
    data(boot)
    whole(boot, "--sizes", (10, 30))
    boot.add_argument("--copies", type=int, default=999, help="default 999")
    level(boot)

    one = command("sample", "an interval and tests for your own numbers")
    one.add_argument("values", type=float, nargs="*", default=list(PASTEIS))
    one.add_argument("--claim", type=float, default=120.0, help="default 120")
    one.add_argument("--sigma", type=float, help="the standard deviation, if known")
    one.add_argument("--sides", choices=testing.SIDES, default="two")
    level(one)

    wrong = command("errors", "how often a true claim is rejected", 20_000)
    data(wrong)
    whole(wrong, "--sizes", (5, 10, 30, 100))
    alpha(wrong)

    power = command("power", "how often a false claim is rejected", 20_000)
    power.add_argument(
        "--shifts",
        type=float,
        nargs="+",
        default=[0.2, 0.5, 1.0],
        help="how far the truth is from the claim, in standard deviations",
    )
    whole(power, "--sizes", (10, 30))
    alpha(power)

    peek = command("peek", "a test that is done again while the data arrive", 20_000)
    peek.add_argument("--looks", type=int, default=10, help="default 10")
    peek.add_argument("--group", type=int, default=10, help="values between looks")
    alpha(peek)

    command("p-values", "the p-values of a true claim", 20_000)
    command("mermaid", "the four charts of the concept notes, in Mermaid")
    for name, text in (
        ("plot", "write the SVG charts, with matplotlib"),
        ("page", "write an interactive page about the central limit theorem"),
    ):
        command(name, text).add_argument(
            "--out", default="build/plots", help="default build/plots"
        )
    command("demo", "a scripted session that checks each scene")
    return parser.parse_args(argv)


def check_numbers(args: argparse.Namespace) -> None:
    ranges = {
        "seed": (0, 2**63),
        "draws": (100, 5_000_000),
        "repeats": (100, 1_000_000),
        "runs": (2, 100_000),
        "points": (2, 100_000),
        "copies": (100, 10_000),
        "size": (2, 100_000),
        "count": (1, 200),
        "looks": (1, 100),
        "group": (1, 1000),
    }
    for name, (low, high) in ranges.items():
        value = getattr(args, name, None)
        if value is not None and not low <= value <= high:
            raise ValueError(
                f"--{name} must be between {low} and {high:,}, not {value}"
            )
    least = {"limit": 1, "bootstrap": 3}.get(args.command, 2)
    for size in getattr(args, "sizes", []):
        if not least <= size <= 100_000:
            raise ValueError(f"--sizes must be between {least} and 100,000, not {size}")
        if size * getattr(args, "repeats", 1) > 2_000_000_000:
            raise ValueError("that is more than 2,000,000,000 draws; use fewer repeats")
    for count in getattr(args, "counts", []):
        if not 1 <= count <= 10_000_000:
            raise ValueError(f"--counts must be between 1 and 10,000,000, not {count}")
    if args.command in ("estimate", "race"):
        top = max(args.counts) if args.command == "estimate" else args.points
        if top * args.runs > 1_000_000_000:
            raise ValueError("that is more than 1,000,000,000 points; use fewer runs")
    if args.command == "race" and args.points * args.runs > 20_000_000:
        raise ValueError("the race keeps 20,000,000 points at most; use fewer runs")
    if hasattr(args, "level"):
        check_level(args.level)
    if hasattr(args, "alpha") and not 0 < args.alpha < 1:
        raise ValueError(f"--alpha must be between 0 and 1, not {args.alpha:g}")


def proportion_cases(args: argparse.Namespace) -> list[tuple[int, float]]:
    """Every size with every proportion, or the usual cases when neither is given."""
    if not args.sizes and not args.p:
        return list(CASES)
    if not args.sizes or not args.p:
        raise ValueError("give both --sizes and --p, or neither")
    if max(args.sizes) > 5000:
        raise ValueError("--sizes of a proportion go up to 5,000 here")
    return [(size, p) for size in args.sizes for p in args.p]


def lines_of(args: argparse.Namespace, style: Style) -> list[str]:
    seed = args.seed
    match args.command:
        case "draw":
            one = chosen(args)
            draws = one.sample(args.draws, np.random.default_rng(seed))
            return report.draw_report(one, draws, style)
        case "limit":
            return report.limit_report(
                args.source, args.sizes, args.repeats, seed, style
            )
        case "estimate":
            counts = sorted(set(args.counts))
            return report.estimate_report(args.problem, counts, args.runs, seed, style)
        case "race":
            return report.race_report(args.points, args.runs, seed, style)
        case "mean":
            return report.mean_report(
                DATA[args.data], args.sizes, args.level, args.repeats, seed, style
            )
        case "proportion":
            cases = proportion_cases(args)
            return report.proportion_report(
                cases, args.level, args.repeats, seed, style
            )
        case "fan":
            return report.fan_report(
                DATA[args.data], args.size, args.count, args.level, seed, style
            )
        case "bootstrap":
            return report.bootstrap_report(
                DATA[args.data],
                args.sizes,
                args.level,
                args.repeats,
                args.copies,
                seed,
                style,
            )
        case "sample":
            values = np.array(args.values)
            if not (np.isfinite(values).all() and math.isfinite(args.claim)):
                raise ValueError("every value has to be a finite number")
            return report.sample_report(
                values, args.claim, args.sigma, args.level, args.sides, style
            )
        case "errors":
            return report.errors_report(
                DATA[args.data], args.sizes, args.alpha, args.repeats, seed, style
            )
        case "power":
            return report.power_report(
                args.shifts, args.sizes, args.alpha, args.repeats, seed, style
            )
        case "peek":
            return report.peeking_report(
                args.looks, args.group, args.alpha, args.repeats, seed, style
            )
        case "mermaid":
            return list(report.charts(seed).values())
        case _:
            return report.p_value_report(20, args.repeats, seed, style)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from montecarlo.demo import play

        return play(out, style)
    try:
        check_numbers(args)
        if args.command == "page":
            from montecarlo.page import write_page

            print(f"wrote {write_page(Path(args.out), args.seed).as_posix()}", file=out)
            return 0
        if args.command == "plot":
            try:
                from montecarlo.plots import write_plots
            except ImportError:
                print(
                    "The charts need matplotlib, which is not installed. "
                    "Install it with 'pip install matplotlib', or run the command in the container.",
                    file=out,
                )
                return 3
            for path in write_plots(Path(args.out), args.seed):
                print(f"wrote {path.as_posix()}", file=out)
            return 0
        print("\n".join(lines_of(args, style)), file=out)
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
    return 0
