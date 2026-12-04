"""The terminal interface: python -m abtest."""

import argparse
import math
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from abtest import report
from abtest.counts import CASES, Case, Counts, read_counts
from abtest.looks import Plan
from beta_binomial.beta import Beta
from markov.render import Style

EXAMPLES = """examples:
  python -m abtest report 24/200 36/200
  python -m abtest report bell --prior 6 44
  python -m abtest prior choir
  python -m abtest size --sizes 20 200 --rates 0.02 0.5
  python -m abtest looks --rate 0.3 --step 25 --looks 40
"""


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m abtest",
        description="Which of two variants is better: Beta posteriors beside the two-proportion z test.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, text: str) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        added.add_argument("--seed", type=int, default=2026, help="default 2026")
        return added

    def data(added: argparse.ArgumentParser) -> None:
        added.add_argument(
            "data",
            nargs="*",
            default=["ferry"],
            metavar="counts",
            help=f"the counts of A and of B, such as 24/200 36/200, or a case: {', '.join(CASES)}; default ferry",
        )

    def prior(added: argparse.ArgumentParser) -> None:
        added.add_argument(
            "--prior",
            type=float,
            nargs=2,
            metavar=("a", "b"),
            help="Beta(a, b) for both variants, default 1 1",
        )

    def alpha(added: argparse.ArgumentParser) -> None:
        added.add_argument(
            "--alpha",
            type=float,
            default=0.05,
            help="level of the z test, default 0.05",
        )

    def rules(added: argparse.ArgumentParser) -> None:
        alpha(added)
        added.add_argument(
            "--sure",
            type=float,
            default=0.975,
            help="least probability for a winner, default 0.975",
        )
        added.add_argument(
            "--care",
            type=float,
            default=0.005,
            help="largest expected loss for a winner, default 0.005",
        )

    def runs(added: argparse.ArgumentParser) -> None:
        added.add_argument("--runs", type=int, default=20_000, help="default 20000")

    def plan(added: argparse.ArgumentParser) -> None:
        added.add_argument(
            "--step",
            type=int,
            default=50,
            help="people in each variant between looks, default 50",
        )
        added.add_argument("--looks", type=int, default=20, help="default 20")

    rules(command("cases", "the invented cases, and what three rules say about each"))

    full = command("report", "the full report of two counts, and how to read it")
    data(full)
    prior(full)
    rules(full)
    full.add_argument("--draws", type=int, default=100_000, help="default 100000")

    prob = command("prob", "P(B > A) and the expected losses by every road")
    data(prob)
    prior(prob)
    prob.add_argument(
        "--draws",
        type=int,
        nargs="+",
        default=[1000, 10_000, 100_000, 1_000_000],
        help="default 1000 to 1000000",
    )

    priors = command("prior", "the same counts with several priors")
    data(priors)
    prior(priors)
    rules(priors)

    size = command("size", "how often one look at the z test is a false alarm")
    size.add_argument("--sizes", type=int, nargs="+", default=[20, 100, 1000])
    size.add_argument("--rates", type=float, nargs="+", default=[0.02, 0.12, 0.5])
    alpha(size)
    runs(size)

    peek = command("looks", "repeated looks at two equal variants")
    peek.add_argument("--rate", type=float, default=0.12, help="of both, default 0.12")
    plan(peek)
    prior(peek)
    rules(peek)
    runs(peek)

    worlds = command("worlds", "what the rules claim when they stop, and what is true")
    plan(worlds)
    rules(worlds)
    runs(worlds)

    command("plot", "write the SVG charts, with matplotlib").add_argument(
        "--out", default="build/plots", help="default build/plots"
    )
    command("demo", "a scripted session that checks each scene")
    return parser.parse_args(argv)


def check_numbers(args: argparse.Namespace) -> None:
    ranges = {
        "seed": (0, 2**63),
        "runs": (100, 200_000),
        "draws": (100, 5_000_000),
        "step": (1, 1000),
        "looks": (1, 100),
        "sizes": (2, 3000),
    }
    for name, (low, high) in ranges.items():
        given = getattr(args, name, None)
        values = given if isinstance(given, list) else [given]
        for value in values:
            if value is not None and not low <= value <= high:
                raise ValueError(
                    f"--{name} must be between {low} and {high:,}, not {value}"
                )
    if hasattr(args, "step") and args.step * args.looks > 2000:
        raise ValueError(
            f"the tables go up to 2,000 people in each variant, and {args.looks} looks of {args.step} need "
            f"{args.looks * args.step:,}; use fewer looks or a smaller step"
        )
    if hasattr(args, "step") and args.runs * args.looks > 5_000_000:
        raise ValueError("that is more than 5,000,000 looks in all; use fewer runs")
    for rate in [getattr(args, "rate", None), *getattr(args, "rates", [])]:
        if rate is not None and not 0.001 <= rate <= 0.999:
            raise ValueError(f"a rate must be between 0.001 and 0.999, not {rate:g}")


def chosen_prior(args: argparse.Namespace) -> Beta | None:
    if getattr(args, "prior", None) is None:
        return None
    for value in args.prior:
        if not (math.isfinite(value) and 0.5 <= value <= 100_000):
            raise ValueError(
                f"--prior takes two numbers between 0.5 and 100,000, not {value:g}"
            )
    return Beta(*args.prior)


def chosen_counts(args: argparse.Namespace) -> tuple[Counts, Counts, Case | None]:
    """Two counts, or the name of a case."""
    match args.data:
        case [name] if name in CASES:
            return *CASES[name].counts, CASES[name]
        case [name] if "/" not in name:
            raise ValueError(
                f"there is no case called {name!r}; the cases are {', '.join(CASES)}"
            )
        case [a, b]:
            counts = read_counts(a), read_counts(b)
            if max(one.shown for one in counts) > 1_000_000:
                raise ValueError("a variant can have up to 1,000,000 people here")
            return *counts, None
    raise ValueError("give the counts of A and of B, such as 24/200 36/200")


def lines_of(args: argparse.Namespace, style: Style) -> list[str]:
    plan = Plan(
        getattr(args, "step", 50),
        getattr(args, "looks", 20),
        getattr(args, "alpha", 0.05),
        getattr(args, "sure", 0.975),
        getattr(args, "care", 0.005),
        chosen_prior(args) or Plan.prior,
    )
    match args.command:
        case "cases":
            return report.cases_report(plan, style)
        case "report":
            A, B, case = chosen_counts(args)
            return report.full_report(A, B, plan, args.draws, args.seed, style, case)
        case "prob":
            A, B, _ = chosen_counts(args)
            draws = sorted(set(args.draws))
            return report.prob_report(A, B, plan.prior, draws, args.seed, style)
        case "prior":
            A, B, _ = chosen_counts(args)
            return report.prior_report(A, B, plan, chosen_prior(args), style)
        case "size":
            return report.size_report(
                args.sizes, args.rates, args.alpha, args.runs, args.seed, style
            )
        case "looks":
            return report.looks_report(plan, args.rate, args.runs, args.seed, style)
        case _:
            return report.worlds_report(plan, args.runs, args.seed, style)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from abtest.demo import play

        return play(out, style)
    try:
        check_numbers(args)
        if args.command == "plot":
            try:
                from abtest.plots import write_plots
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
