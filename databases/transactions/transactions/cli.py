"""The commands of the program."""

import argparse
import sys
from pathlib import Path

from transactions import scenario as scenarios
from transactions.costs import measure_recovery
from transactions.crashes import crash_everywhere, measure
from transactions.engine import RULES, EngineError
from transactions.interleave import Outcome, run_schedule, take_census
from transactions.scenario import ScenarioError, Session, run_scenario, show_history
from transactions.schedule import ScheduleError, parse_schedule, transactions_of
from transactions.view import Painter, show_value, table, wants_colors

FOLDER = Path(__file__).resolve().parent.parent / "scenarios"
LARGEST_CENSUS = 14  # operations, with the commits


def find_scenario(name: str) -> Path:
    """A file, or the name of one of the scenarios that come with the program."""
    path = Path(name)
    return path if path.exists() else FOLDER / f"{name}.txt"


def read_lines(name: str) -> list[str]:
    return find_scenario(name).read_text(encoding="utf-8").splitlines()


def command_list(paint: Painter) -> int:
    rows = []
    for path in sorted(FOLDER.glob("*.txt")):
        first = path.read_text(encoding="utf-8").splitlines()[0]
        rows.append([paint(path.stem, "cyan"), first.lstrip("# ")])
    print(table(["scenario", "what happens"], rows))
    print(
        "\nrun <scenario> plays one of them, or a file of yours. --help lists the other commands."
    )
    return 0


def command_run(arguments: argparse.Namespace, paint: Painter) -> int:
    run_scenario(read_lines(arguments.scenario), print, paint)
    return 0


def command_shell(paint: Painter) -> int:
    """Reads the lines of a scenario from the terminal. A wrong line changes nothing."""
    terminal = sys.stdin.isatty()
    session, failed = Session(print, paint), False
    print("Type the lines of a scenario. help lists them, and quit ends.")
    while True:
        print(paint(">", "green"), end=" ", flush=True)
        line = sys.stdin.readline()
        if not line or line.strip() == "quit":
            print()
            return 1 if failed and not terminal else 0
        if not terminal:
            print(line.rstrip("\n"))
        if line.strip() == "help":
            print((scenarios.__doc__ or "").split("\n\n", 1)[1].rstrip())
            continue
        try:
            session.execute(line)
        except (ScenarioError, EngineError) as error:
            failed = True
            print(f"{paint('error:', 'red')} {error}")


def command_crash_test(arguments: argparse.Namespace, paint: Painter) -> int:
    """Crashes a workload before each operation on the disk."""
    broken = [arguments.break_rule] if arguments.break_rule else []
    workload = measure(read_lines(arguments.scenario), broken)
    results = list(crash_everywhere(workload))
    rows = []
    for result in results:
        if result.kept != "nothing" and not result.problem and not arguments.all:
            continue
        values = " ".join(f"{key}={show_value(value)}" for key, value in result.values.items())
        verdict = paint(result.problem, "red") if result.problem else paint("right", "green")
        counts = [result.answered, result.found, result.report.repeated, result.report.undone]
        rows.append(
            [result.point, result.during, result.operation, result.kept, *counts, values, verdict]
        )
    titles = [
        "",
        "during",
        "crash before",
        "kept",
        "answered",
        "found",
        "repeated",
        "undone",
        "values after",
    ]
    print(table([*titles, ""], rows, right=[0, 4, 5, 6, 7]))
    wrong = sum(bool(result.problem) for result in results)
    print(
        f"\n{len(workload.operations) + 1} points, {len(results)} crashes with the parts that may survive: "
        + (paint(f"{wrong} ended wrong.", "red") if wrong else paint("all of them right.", "green"))
    )
    print(
        "answered: commits that returned before the crash. found: commits whose records survived.\n"
        "The values have to be those after the commits found, and no commit answered may be missing."
    )
    return 1 if wrong else 0


def show_outcome(outcome: Outcome, paint: Painter) -> str:
    """One column for each transaction, as in the textbooks, and the locks after each moment."""
    names = transactions_of(outcome.asked)
    rows = []
    for row in outcome.rows:
        color = "yellow" if row.text.endswith("waits") else "grey" if "(" == row.text[0] else None
        color = "red" if row.text.startswith(("deadlock", "a")) else color
        text = paint(row.text, color) if color else row.text
        rows.append([*(text if name == row.transaction else "" for name in names), row.locks])
    return table([*names, "locks"], rows)


def command_schedule(arguments: argparse.Namespace, paint: Painter) -> int:
    schedule = parse_schedule(" ".join(arguments.operations))
    print(paint("As it is written, without locks", "bold"))
    print(show_history(schedule, "asked"))
    outcome = run_schedule(schedule)
    print("\n" + paint("With strict two-phase locking", "bold"))
    print(show_outcome(outcome, paint))
    print("\n" + show_history(outcome.done))
    if outcome.deadlocks:
        print(f"deadlocks: {outcome.deadlocks}")
    elif not outcome.waits:
        print("Nothing had to wait: two-phase locking allows this schedule.")
    else:
        print(
            "Something had to wait: two-phase locking does not allow the schedule as it is written."
        )
    return 0


def command_census(arguments: argparse.Namespace, paint: Painter) -> int:
    schedule = parse_schedule(" ".join(arguments.operations))
    size = len(schedule) + len(transactions_of(schedule))
    if size > LARGEST_CENSUS:
        raise ScheduleError(f"too many ways to mix them: give at most {LARGEST_CENSUS} operations")
    census = take_census(schedule)
    rows = [
        ["ways to mix the transactions", census.total],
        ["conflict-serialisable", census.serialisable],
        ["done in the order asked by two-phase locking", census.as_asked],
        ["with something that waited", census.delayed],
        ["with a deadlock", census.deadlocked],
        ["serialisable, and not done in the order asked", census.blocked_though_serialisable],
        ["results of two-phase locking that are not serialisable", census.broken],
    ]
    print(table(["schedules", ""], rows, right=[1]))
    return 1 if census.broken else 0


def command_costs(arguments: argparse.Namespace) -> int:
    rows = []
    for every in (None, 500, 100, 20, 5):
        cost = measure_recovery(every, arguments.transactions)
        rows.append(
            [
                "never" if every is None else f"every {every}",
                cost.records_read,
                cost.bytes_read,
                cost.repeated,
                cost.undone,
                cost.blocks_in_recovery,
                cost.blocks_before,
            ]
        )
    print(
        f"{arguments.transactions} transactions, of two changes each, and a crash in the next one:\n"
    )
    titles = ["checkpoint", "records read", "bytes", "repeated", "undone", "blocks moved"]
    print(table([*titles, "blocks written before"], rows, right=range(1, 7)))
    print(
        "\nblocks moved: read and written by the recovery. blocks written before: by the transactions"
    )
    print(
        "and by the checkpoints, until the crash. The numbers are counts, the same on every machine."
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="transactions",
        description="Undo/redo logging with checkpoints, and strict two-phase locking.",
    )
    parser.add_argument(
        "--no-color", action="store_true", help="no colours; NO_COLOR does the same"
    )
    commands = parser.add_subparsers(dest="command", metavar="command")
    commands.add_parser("list", help="the scenarios that come with the program")
    run = commands.add_parser("run", help="play a scenario, and show the log and the disk")
    run.add_argument("scenario", help="the name of a scenario, or a file")
    commands.add_parser("shell", help="type the lines of a scenario one by one")
    crash = commands.add_parser("crash-test", help="crash a workload at every point and recover")
    crash.add_argument("scenario", nargs="?", default="workload", help="without it, workload")
    crash.add_argument(
        "--all",
        action="store_true",
        help="show also the crashes that keep a part of what was moving",
    )
    crash.add_argument("--break", dest="break_rule", choices=RULES, help="do without a rule")
    schedule = commands.add_parser("schedule", help="check a schedule, and run it with locks")
    schedule.add_argument("operations", nargs="+", help="such as r1(A) w2(A) w1(A) c1 c2")
    census = commands.add_parser(
        "census", help="run every way to mix the transactions of a schedule"
    )
    census.add_argument("operations", nargs="+", help="such as r1(A) w1(A) r2(A) w2(A)")
    costs = commands.add_parser("costs", help="measure the recovery with and without checkpoints")
    costs.add_argument("--transactions", type=int, default=999, help="without it, 999")
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = build_parser().parse_args(argv)
    paint = Painter(wants_colors(arguments.no_color))
    try:
        match arguments.command:
            case "run":
                return command_run(arguments, paint)
            case "shell":
                return command_shell(paint)
            case "crash-test":
                return command_crash_test(arguments, paint)
            case "schedule":
                return command_schedule(arguments, paint)
            case "census":
                return command_census(arguments, paint)
            case "costs":
                return command_costs(arguments)
            case _:
                return command_list(paint)
    except FileNotFoundError:
        print(f"there is no scenario {arguments.scenario}. list shows them.", file=sys.stderr)
    except (ScenarioError, ScheduleError, EngineError) as error:
        print(f"error: {error}", file=sys.stderr)
    return 1
