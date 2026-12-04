"""The terminal interface: python -m queueing."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from markov.render import Style
from montecarlo.intervals import check_level
from queueing import animation, report, workload
from queueing.engine import Simulation
from queueing.experiment import Queue, draw, queue_at
from queueing.services import LAWS

EXAMPLES = """examples:
  python -m queueing theory --arrival-rate 2.4 --servers 3 4 5
  python -m queueing compare --loads 0.5 0.8 --servers 3
  python -m queueing run --service constant
  python -m queueing events --servers 2
  python -m queueing watch --servers 2 --delay 0.5
  python -m queueing workload ../../operating-systems/cpu-scheduling/workloads/office-microwave.txt
"""


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m queueing",
        description="Queues simulated event by event, beside the formulas. Times are in minutes.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, text: str, seed: bool = True) -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        if seed:
            added.add_argument("--seed", type=int, default=2026, help="default 2026")
        return added

    def number(
        added: argparse.ArgumentParser, flag: str, default: float, text: str = ""
    ) -> None:
        shown = f"{text}, default {default}" if text else f"default {default}"
        added.add_argument(flag, type=type(default), default=default, help=shown)

    def several(
        added: argparse.ArgumentParser, flag: str, default: Sequence[float], text: str
    ) -> None:
        shown = " ".join(f"{one:g}" for one in default)
        added.add_argument(
            flag,
            type=type(default[0]),
            nargs="+",
            default=list(default),
            help=f"{text}, default {shown}",
        )

    def law(added: argparse.ArgumentParser) -> None:
        added.add_argument(
            "--service", choices=LAWS, default="exponential", help="service times"
        )

    def one_queue(added: argparse.ArgumentParser) -> None:
        number(added, "--arrival-rate", 0.8, "customers per minute")
        number(added, "--service-rate", 1.0, "of each server, per minute")
        number(added, "--servers", 1)
        law(added)

    def many_runs(added: argparse.ArgumentParser) -> None:
        number(added, "--runs", 20, "independent runs")
        number(added, "--customers", 20_000, "of each run, after the warm-up")
        number(added, "--level", 0.95, "of the intervals")

    formulas = command("theory", "the formulas, for several numbers of servers", False)
    number(formulas, "--arrival-rate", 0.8, "customers per minute")
    number(formulas, "--service-rate", 1.0, "of each server, per minute")
    several(formulas, "--servers", (1, 2, 3), "numbers of servers")

    one = command("run", "one simulation, from an empty room to an empty room")
    one_queue(one)
    number(one, "--customers", 2000)

    loop = command("events", "the event loop, turn by turn, with its event list")
    one_queue(loop)
    number(loop, "--events", 12)

    moving = command("watch", "the queue drawn after each event")
    one_queue(moving)
    number(moving, "--events", 30)
    number(moving, "--delay", 0.6, "seconds between pictures, on a terminal")

    beside = command("compare", "simulation and theory for several loads")
    several(beside, "--loads", report.LOADS, "loads of each server")
    number(beside, "--servers", 1)
    law(beside)
    many_runs(beside)

    kinds = command("services", "four kinds of service with the same mean")
    number(kinds, "--load", 0.8)
    many_runs(kinds)

    start = command("empty", "a queue that opens empty, at several instants")
    several(start, "--loads", (0.8, 1.0, 1.1), "loads")
    several(start, "--times", (10.0, 100.0, 450.0, 1000.0), "minutes")
    number(start, "--runs", 200)

    wrong = command("mistakes", "five ways to make an interval, and how each one does")
    number(wrong, "--load", 0.8)
    number(wrong, "--experiments", 1000)
    number(wrong, "--level", 0.95)

    held = command("coverage", "how often the intervals hold the mean wait")
    several(held, "--loads", (0.5, 0.8, 0.9), "loads")
    several(held, "--customers", (500, 2000, 8000), "of each run, after the warm-up")
    number(held, "--experiments", 500)
    number(held, "--level", 0.95)

    plan = command("plan", "how many customers a precise answer needs", False)
    several(plan, "--loads", (0.5, 0.8, 0.9, 0.95, 0.99), "loads of each server")
    number(plan, "--servers", 1)
    number(plan, "--precision", 0.05, "half width of the interval, as a share of L")
    number(plan, "--level", 0.95)

    files = command("workload", "a workload file of the CPU scheduler, served", False)
    files.add_argument("file", type=Path)
    number(files, "--servers", 1)
    files.add_argument(
        "--csv", action="store_true", help="only the lines of schedule run --csv"
    )

    command("mermaid", "the charts of the concept note, in Mermaid")
    command("plot", "write the SVG charts, with matplotlib").add_argument(
        "--out", default="build/plots", help="default build/plots"
    )
    command("demo", "a scripted session that checks each scene", False)
    return parser.parse_args(argv)


RANGES = {
    "seed": (0, 2**63),
    "runs": (2, 10_000),
    "experiments": (10, 100_000),
    "events": (1, 10_000),
    "delay": (0, 10),
    "precision": (0.0001, 0.5),
}
MOST_SERVERS = 1000


def check_numbers(args: argparse.Namespace) -> None:
    for name, (low, high) in RANGES.items():
        value = getattr(args, name, None)
        if value is not None and not low <= value <= high:
            raise ValueError(
                f"--{name} must be between {low} and {high:,}, not {value}"
            )
    servers = getattr(args, "servers", 1)
    for c in servers if isinstance(servers, list) else [servers]:
        if not 1 <= c <= MOST_SERVERS:
            raise ValueError(
                f"--servers must be between 1 and {MOST_SERVERS:,}, not {c}"
            )
    customers = getattr(args, "customers", 1)
    least = 0 if args.command == "run" else 1
    for n in customers if isinstance(customers, list) else [customers]:
        if not least <= n <= 2_000_000:
            raise ValueError(
                f"--customers must be between {least} and 2,000,000, not {n}"
            )
    loads = getattr(args, "loads", None) or [getattr(args, "load", 0.5)]
    for load in loads:
        if not 0.01 <= load <= 10:
            raise ValueError(f"a load must be between 0.01 and 10, not {load:g}")
        if load >= 1 and args.command in ("plan", "coverage", "mistakes"):
            raise ValueError(
                f"with a load of {load:g} the line grows for ever, and there is no average to find; use a load below 1"
            )
    for time in getattr(args, "times", []):
        if not 0 < time <= 20_000:
            raise ValueError(f"--times must be above 0 and up to 20,000, not {time:g}")
    if hasattr(args, "level"):
        check_level(args.level)


def opened(args: argparse.Namespace) -> Simulation:
    """A simulation that has not started, with enough customers for the events that will be shown."""
    queue = chosen(args)
    arrivals, work, _ = draw(queue, 0.0, args.events + 1, args.seed)
    return Simulation(queue.servers, arrivals.tolist(), work.tolist())


def chosen(args: argparse.Namespace) -> Queue:
    return Queue(args.arrival_rate, args.service, args.service_rate, args.servers)


def lines_of(args: argparse.Namespace, style: Style) -> list[str]:
    match args.command:
        case "theory":
            return report.theory_report(
                args.arrival_rate, args.service_rate, args.servers, style
            )
        case "run":
            return report.run_report(chosen(args), args.customers, args.seed, style)
        case "events":
            table = animation.event_table(opened(args), args.events, style)
            return [report.describe(chosen(args)), "", *table]
        case "compare":
            return report.compare_report(
                args.loads,
                args.servers,
                args.service,
                args.runs,
                args.customers,
                args.level,
                args.seed,
                style,
            )
        case "services":
            return report.services_report(
                args.load, args.runs, args.customers, args.level, args.seed, style
            )
        case "empty":
            times = sorted(set(args.times))
            return report.empty_report(args.loads, times, args.runs, args.seed, style)
        case "mistakes":
            return report.mistakes_report(
                args.load, args.experiments, args.level, args.seed, style
            )
        case "coverage":
            return report.coverage_report(
                args.loads,
                args.customers,
                args.experiments,
                args.level,
                args.seed,
                style,
            )
        case "plan":
            return report.plan_report(
                args.loads, args.precision, args.level, args.servers, style
            )
        case "workload":
            processes = workload.read(args.file)
            if args.csv:
                return workload.csv(processes, args.servers)
            return report.workload_report(
                processes, args.servers, args.file.name, style
            )
        case _:
            return list(report.charts(args.seed).values())


def check_work(args: argparse.Namespace) -> None:
    """Refuses what would take hours, before it starts."""
    if args.command in ("compare", "services"):
        loads = args.loads if args.command == "compare" else [args.load] * len(LAWS)
        total = 0.0
        for load in loads:
            queue = queue_at(load, servers=args.servers if "servers" in args else 1)
            warm_up = queue.arrival_rate * queue.warm_up if load < 1 else 0.0
            total += args.runs * (args.customers + warm_up)
        if total > 200_000_000:
            raise ValueError(
                f"that is {total:,.0f} customers; use fewer runs or customers, or smaller loads"
            )
    if args.command == "coverage":
        most = 20 * args.experiments * max(args.customers)
        if most > 20_000_000_000:
            raise ValueError(
                f"that is {most:,} customers; use fewer experiments or customers"
            )


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from queueing.demo import play

        return play(out, style)
    try:
        check_numbers(args)
        check_work(args)
        if args.command == "watch":
            print(report.describe(chosen(args)), end="\n\n", file=out)
            animation.watch(opened(args), args.events, args.delay, out, style)
            return 0
        if args.command == "plot":
            try:
                from queueing.plots import write_plots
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
    except KeyboardInterrupt:
        print(file=out)
        return 130
    return 0
