"""The terminal interface: python -m lp."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from lp import report
from lp.branch import NODES
from lp.model import Model
from lp.reader import load
from lp.simplex import RULES
from lp.text import Style

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
HELP = """examples:
  python -m lp solve workshop --steps
  python -m lp solve beale --rule largest
  python -m lp tree circus
  python -m lp sensitivity circus
  python -m lp compare
  python -m lp tour ../travelling-salesman/examples/cafes.tsp
"""


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m lp",
        description="Solves linear and integer programs in exact fractions.",
        epilog=HELP,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, text: str, program: bool = True) -> argparse.ArgumentParser:
        made = commands.add_parser(name, help=text, description=text)
        if program:
            made.add_argument("program", help="a file, or the name of one in examples/")
        return made

    def limited(made: argparse.ArgumentParser) -> None:
        made.add_argument(
            "--nodes",
            type=int,
            default=NODES,
            help=f"the most relaxations to solve, default {NODES}",
        )

    command("list", "the programs in examples/", program=False)
    solve = command("solve", "the best point of a program, with its proof")
    solve.add_argument("--steps", action="store_true", help="print every tableau")
    solve.add_argument(
        "--rule",
        choices=RULES,
        default="bland",
        help="how to choose the entering column, default bland",
    )
    solve.add_argument(
        "--relax",
        action="store_true",
        help="forget that some variables have to be whole",
    )
    limited(solve)
    tree = command("tree", "the tree of branch and bound")
    tree.add_argument(
        "--lines", type=int, default=60, help="the most lines of the tree, default 60"
    )
    limited(tree)
    command(
        "sensitivity", "the prices of the constraints, and how far each number can move"
    )
    compare = command(
        "compare", "the same programs in HiGHS, through SciPy", program=False
    )
    compare.add_argument(
        "programs", nargs="*", help="files or names; without them, every example"
    )
    limited(compare)
    tour = command(
        "tour",
        "the shortest tour of a small TSPLIB file, as an integer program",
        program=False,
    )
    tour.add_argument("file", help="a file with the edge weights EUC_2D")
    cost = command(
        "cost",
        "the time and the digits of the fractions, on random programs",
        program=False,
    )
    cost.add_argument(
        "sizes", type=int, nargs="*", default=[5, 10, 20, 40], help="default 5 10 20 40"
    )
    cost.add_argument("--seed", type=int, default=2026, help="default 2026")
    plot = command(
        "plot", "write SVG charts of a program with two variables, with matplotlib"
    )
    plot.add_argument("--out", default="build/plots", help="default build/plots")
    command("demo", "a scripted session that checks each scene", program=False)
    return parser.parse_args(list(argv))


def names() -> list[str]:
    return sorted(path.stem for path in EXAMPLES.glob("*.lp"))


def find(text: str) -> Model:
    path = Path(text)
    if not path.is_file():
        if text not in names():
            raise ValueError(
                f"there is no file {text}, and the examples are {', '.join(names())}"
            )
        path = EXAMPLES / f"{text}.lp"
    if path.stat().st_size > 100_000:
        raise ValueError(f"{path.name} has more than 100,000 bytes")
    try:
        return load(path)
    except UnicodeDecodeError:
        raise ValueError(f"{path.name} is not a text in UTF-8") from None


def between(name: str, value: int, low: int, high: int) -> None:
    if not low <= value <= high:
        raise ValueError(f"{name} must be between {low} and {high:,}, not {value}")


def list_report() -> list[str]:
    lines = []
    for name in names():
        first = (EXAMPLES / f"{name}.lp").read_text(encoding="utf-8").splitlines()[0]
        lines.append(f"  {name:10}{first.lstrip('# ')}")
    return lines


def answer(args: argparse.Namespace, style: Style) -> tuple[list[str], int]:
    if hasattr(args, "nodes"):
        between("--nodes", args.nodes, 1, 100_000)
    match args.command:
        case "list":
            return list_report(), 0
        case "solve":
            return report.solve_report(
                find(args.program), args.rule, args.steps, args.relax, args.nodes, style
            ), 0
        case "tree":
            between("--lines", args.lines, 1, 100_000)
            return report.tree_report(
                find(args.program), args.nodes, args.lines, style
            ), 0
        case "sensitivity":
            return report.sensitivity_report(find(args.program), style), 0
        case "compare":
            models = [find(one) for one in args.programs or names()]
            lines, good = report.compare_report(models, args.nodes, style)
            return lines, 0 if good else 1
        case "tour":
            from lp.tour import read_cities, solve_tour

            path = Path(args.file)
            if not path.is_file():
                raise ValueError(f"there is no file {args.file}")
            return report.tour_report(solve_tour(read_cities(path)), style), 0
        case "cost":
            for size in args.sizes:
                between("a size", size, 1, 60)
            return report.cost_report(args.sizes, args.seed, style), 0
        case _:
            from lp.plots import write_plots

            return [
                f"wrote {path.as_posix()}"
                for path in write_plots(find(args.program), Path(args.out))
            ], 0


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from lp.demo import play

        return play(out, style)
    try:
        lines, status = answer(args, style)
    except ImportError as error:
        print(
            f"This command needs {(error.name or 'a package').split('.')[0]}, which is not installed. "
            "Install it with pip, or run the command in the container.",
            file=out,
        )
        return 3
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
    print("\n".join(lines), file=out)
    return status
