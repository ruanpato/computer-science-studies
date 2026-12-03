"""The terminal interface: python -m randomised."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from random import Random, SystemRandom
from typing import TextIO

from randomised import bloom, report
from randomised.report import Style
from randomised.reservoir import algorithm_l

EXAMPLES = """examples:
  python -m randomised sort --sizes 100 1000
  python -m randomised prime 561 2147483647
  python -m randomised liars 91 561 88831
  python -m randomised rsa --keys 3
  python -m randomised bits --add pastel coxinha --ask pastel pudim
  ls | python -m randomised pick 3
"""
# A Carmichael number, the number that deceives the bases 2, 3, 5 and 7, the largest int, and a product of two primes.
NUMBERS = (561, 3_215_031_751, 2_147_483_647, 1_433_895_289)
# The worst kind (p = 2 q - 1), a Carmichael number, and the first one that deceives base 2.
COMPOSITES = (91, 561, 2047, 88_831)
MENU = ("pastel", "coxinha", "pamonha", "brigadeiro")
ASKED = ("pastel", "quibe", "sushi", "pudim")
HASHING = ((10, 8), (100, 8), (1000, 8), (1000, 12), (1000, 16))


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m randomised",
        description="Randomised algorithms, each one with an experiment that checks its promise.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, text: str) -> argparse.ArgumentParser:
        return commands.add_parser(name, help=text, description=text)

    def whole(
        added: argparse.ArgumentParser, flag: str, value: int, what: str = ""
    ) -> None:
        text = f"{what}, default {value}" if what else f"default {value}"
        added.add_argument(flag, type=int, default=value, help=text)

    def several(
        added: argparse.ArgumentParser, flag: str, values: Sequence[int]
    ) -> None:
        shown = " ".join(map(str, values))
        added.add_argument(
            flag, type=int, nargs="+", default=list(values), help=f"default {shown}"
        )

    sort = command("sort", "the comparisons of quicksort against their expected number")
    several(sort, "--sizes", (10, 100, 1000))
    whole(sort, "--runs", 200, "sorts of each size")

    spread = command("spread", "how the number of comparisons varies, with its law")
    whole(spread, "--size", 30, "items to sort, up to 100")
    whole(spread, "--runs", 20_000)

    prime = command("prime", "tests numbers with Miller-Rabin, and shows its reasons")
    prime.add_argument("numbers", type=int, nargs="*", default=list(NUMBERS))
    whole(prime, "--rounds", 20, "random bases for each number")

    liars = command("liars", "the bases that deceive the test, counted and measured")
    liars.add_argument("numbers", type=int, nargs="*", default=list(COMPOSITES))
    whole(liars, "--runs", 20_000)

    race = command("race", "Miller-Rabin against trial division, counted and timed")
    several(race, "--digits", (4, 6, 8, 10, 12))

    key = command("rsa", "small RSA keys for the program in security/rsa")
    whole(key, "--keys", 5)
    key.add_argument(
        "--lines", action="store_true", help="only 'n e c', the input of that program"
    )

    rate = command("bloom", "the false positives of a Bloom filter against the theory")
    whole(rate, "--items", 1000)
    several(rate, "--bits-per-item", (2, 4, 6, 8, 10, 12, 16))
    whole(rate, "--queries", 50_000)
    rate.add_argument(
        "--scheme", choices=bloom.SCHEMES, default="double", help="default double"
    )

    bits = command("bits", "a filter small enough to see its bits")
    bits.add_argument("--add", nargs="+", default=list(MENU), metavar="KEY")
    bits.add_argument("--ask", nargs="+", default=list(ASKED), metavar="KEY")
    whole(bits, "--bits", 32)
    whole(bits, "--hashes", 3)

    hashing = command("hashing", "the hash functions against ideal ones")
    whole(hashing, "--filters", 200)

    queue = command("reservoir", "how often each item of a stream is sampled")
    whole(queue, "--items", 20)
    whole(queue, "--size", 5, "of the sample")
    whole(queue, "--runs", 20_000)

    pick = command("pick", "some lines of the standard input, chosen at random")
    pick.add_argument("count", type=int)
    pick.add_argument("--seed", type=int, help="without it, every run is another")

    charts = command("plot", "five charts as SVG files")
    charts.add_argument("--out", default="build/plots", help="default build/plots")
    command("mermaid", "the charts of the concept note")
    command("demo", "a scripted session, without input")
    for name, added in commands.choices.items():
        if name not in ("pick", "bits", "bloom", "demo"):
            added.add_argument("--seed", type=int, default=2026, help="default 2026")
    return parser.parse_args(argv)


def check_numbers(args: argparse.Namespace) -> None:
    """The limits that keep a command from running for hours, or from dividing by zero."""
    limits = {
        "runs": (1, 1_000_000),
        "rounds": (1, 1000),
        "keys": (1, 1000),
        "filters": (2, 10_000),
        "queries": (1, 1_000_000),
        "items": (1, 10_000),
        "bits": (1, 512),
        "hashes": (1, 32),
        "count": (1, 1_000_000),
    }
    for name, (low, high) in limits.items():
        value = getattr(args, name, None)
        if value is not None and not low <= value <= high:
            raise ValueError(f"--{name} goes from {low:,} to {high:,}, not {value:,}")
    lists = {"sizes": (3, 5000), "digits": (2, 14), "bits_per_item": (1, 32)}
    for name, (low, high) in lists.items():
        for value in getattr(args, name, ()):
            if not low <= value <= high:
                flag = name.replace("_", "-")
                raise ValueError(
                    f"--{flag} takes numbers from {low:,} to {high:,}, not {value:,}"
                )
    if args.command == "spread" and not 3 <= args.size <= 100:
        raise ValueError(f"--size goes from 3 to 100, not {args.size:,}")
    if args.command == "reservoir" and not 1 <= args.size <= args.items <= 100:
        raise ValueError(
            "the sample needs at least one item, and the queue goes from its size to 100"
        )


def lines_of(args: argparse.Namespace, style: Style) -> list[str]:
    match args.command:
        case "sort":
            return report.sort_report(args.sizes, args.runs, args.seed, style)
        case "spread":
            return report.spread_report(args.size, args.runs, args.seed, style)
        case "prime":
            return report.prime_report(args.numbers, args.rounds, args.seed, style)
        case "liars":
            return report.liars_report(args.numbers, args.runs, args.seed, style)
        case "race":
            return report.race_report(args.digits, args.seed, style)
        case "rsa":
            if args.lines:
                return report.rsa_lines(args.keys, args.seed)
            return report.rsa_report(args.keys, args.seed, style)
        case "bloom":
            return report.bloom_report(
                args.items, args.bits_per_item, args.queries, args.scheme, style
            )
        case "bits":
            return report.bits_report(args.add, args.ask, args.bits, args.hashes, style)
        case "hashing":
            return report.hashing_report(HASHING, args.filters, args.seed, style)
        case "reservoir":
            return report.reservoir_report(
                args.items, args.size, args.runs, args.seed, style
            )
        case _:
            from randomised.plots import mermaid

            return list(mermaid(args.seed).values())


def main(
    argv: Sequence[str] | None = None,
    out: TextIO = sys.stdout,
    source: TextIO = sys.stdin,
) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from randomised.demo import play

        return play(out, style)
    try:
        check_numbers(args)
        if args.command == "pick":
            rng = SystemRandom() if args.seed is None else Random(args.seed)
            for line in algorithm_l(source, args.count, rng).items:
                print(line.rstrip("\n"), file=out)
            return 0
        if args.command == "plot":
            from randomised.plots import write_plots

            for path in write_plots(Path(args.out), args.seed):
                print(f"wrote {path.as_posix()}", file=out)
            return 0
        print("\n".join(lines_of(args, style)), file=out)
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
    except ImportError as error:
        print(
            f"This command needs {error.name}, which is not installed. Install it with 'pip install {error.name}', or "
            "run the command in the container.",
            file=out,
        )
        return 3
    return 0
