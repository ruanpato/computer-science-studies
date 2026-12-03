"""The command line: problems shown, solved, compared, measured and animated, and plans checked."""

from __future__ import annotations

import argparse
import sys
import time
from collections.abc import Callable
from itertools import permutations
from pathlib import Path

from strips import measure
from strips.ground import Task, bits, ground
from strips.heuristics import HEURISTICS, Relaxation
from strips.language import LanguageError, count, load_domain, load_problem, parse_plan
from strips.model import Domain, Fact, Problem, call, say
from strips.search import (
    BREADTH_FIRST,
    LIMIT,
    METHODS,
    LimitReached,
    Outcome,
    always_shortest,
    solve,
)
from strips.validate import validate
from strips.view import Palette, film, has_towers, moving, strip, table, wants_color

DESCRIPTION = """\
A STRIPS planner. A domain says what can be true and what can be done, a problem says what is true at the start
and what must be true at the end, and the planner searches for the actions in between."""

EXAMPLES = """\
examples:
  python -m strips show worlds/blocks/sussman.problem
  python -m strips plan worlds/blocks/sussman.problem --draw
  python -m strips compare worlds/blocks/turn-*.problem
  python -m strips relax worlds/blocks/sussman.problem
  python -m strips in-turn worlds/blocks/sussman.problem
  python -m strips measure worlds/sofa/film-night.problem
  python -m strips animate worlds/blocks/fridge.problem

The format of the files is in README.md. --no-color or the NO_COLOR variable turns colours off."""


class UsageError(Exception):
    """Something the person at the keyboard can fix; the message says how."""


# Reading the arguments


def read(path: str, load: Callable[[Path], object]):
    try:
        return load(Path(path))
    except OSError as error:
        raise UsageError(f"cannot read {path}: {error.strerror}") from None
    except UnicodeDecodeError:
        raise UsageError(f"{path} is not a text file in UTF-8") from None
    except LanguageError as error:
        where = error.path.as_posix() if error.path else path
        raise UsageError("\n".join(f"{where}:{m.line}: {m.text}" for m in error.mistakes)) from None


def problem_of(path: str) -> Problem:
    if path.endswith(".domain"):
        raise UsageError(
            f"{path} is a domain; give a .problem file, or use 'show' to read a domain"
        )
    return read(path, load_problem)


def whole(least: int) -> Callable[[str], int]:
    def convert(text: str) -> int:
        if not text.isdecimal() or int(text) < least:
            raise argparse.ArgumentTypeError(f"{text!r} is not a whole number from {least}")
        return int(text)

    return convert


def title(thing: Problem | Domain, p: Palette) -> str:
    return p.paint("bold", thing.name) + (f": {thing.title}" if thing.title else "")


def names(facts) -> str:
    return ", ".join(map(str, facts))


def wrapped(head: str, items: list[str], indent: int, width: int = 96) -> str:
    """Items separated by commas, in lines that fit; `head` is at the start of the first."""
    lines, line = [], head.ljust(indent)
    for i, item in enumerate(items):
        piece = item + ("," if i + 1 < len(items) else "")
        if len(line) > indent and len(line) + len(piece) > width:
            lines.append(line.rstrip())
            line = " " * indent
        line += piece + " "
    return "\n".join([*lines, line.rstrip()])


# show


def show(args: argparse.Namespace, p: Palette) -> int:
    if args.file.endswith(".domain"):
        show_domain(read(args.file, load_domain), p)
    else:
        show_problem(problem_of(args.file), p)
    return 0


def show_domain(domain: Domain, p: Palette) -> None:
    print(f"domain {title(domain, p)}\n")
    print(p.paint("head", "  what can be true"))
    forms = [call(q.name, q.parameters) for q in domain.predicates]
    size = max(map(len, forms), default=0)
    for form, predicate in zip(forms, domain.predicates, strict=True):
        print(f"    {form.ljust(size)}  {say(predicate, predicate.parameters)}")
    print(p.paint("head", "\n  what can be done"))
    for action in domain.actions:
        print(f"    {call(action.name, action.parameters)}  {say(action, action.parameters)}")
        needs = [*map(str, action.needs), *(f"{x} != {y}" for x, y in action.different)]
        for word, facts in (
            ("needs", needs),
            ("adds", [*map(str, action.adds)]),
            ("deletes", [*map(str, action.deletes)]),
        ):
            if facts:
                print(wrapped(f"      {word}", facts, 14))


def show_problem(problem: Problem, p: Palette) -> None:
    task = ground(problem)
    print(f"problem {title(problem, p)}")
    print(f"domain  {title(problem.domain, p)}\n")
    if has_towers(problem.domain):
        print(strip(film(problem, [frozenset(problem.start)]), ["start"]) + "\n")
    print(wrapped("  objects", [*problem.objects], 11))
    print(wrapped("  start", [*map(str, problem.start)], 11))
    print(wrapped("  goal", [*map(str, problem.goal)], 11))
    print(
        f"\n  Once the schemas are applied to the objects: {count(len(task.steps), 'action')}, "
        f"{count(len(task.facts), 'fact')} that can change"
        + (f" and {len(task.constant)} that cannot." if task.constant else ".")
    )


# plan


def facts_of(outcome: Outcome) -> list[Fact]:
    return [Fact(step.schema.name, step.arguments) for step in outcome.steps or ()]


def why_not(task: Task, outcome: Outcome, method: str = "") -> str:
    if task.hopeless:
        return f"No plan exists: no sequence of actions makes {names(task.hopeless)} true."
    if outcome.stopped:
        other = "" if method == "relaxed-plan" else ", or try --method relaxed-plan"
        return (
            f"The search stopped at {outcome.expanded:,} states without an answer. "
            f"Give it more with --limit{other}."
        )
    states = count(outcome.expanded, "state")
    return f"No plan exists: the goal is in none of the {states} that the start leads to."


def plan(args: argparse.Namespace, p: Palette) -> int:
    status = 0
    for i, path in enumerate(args.problems):
        problem = problem_of(path)
        task = ground(problem)
        outcome = solve(task, args.method, args.limit)
        if args.bare:
            if outcome.steps is None:
                raise UsageError(f"{path}: {why_not(task, outcome, args.method)}")
            print("\n".join(map(str, outcome.steps)))
            continue
        if i:
            print()
        print(title(problem, p))
        if outcome.steps is None:
            print(f"  {args.method}: {p.paint('bad', why_not(task, outcome, args.method))}")
            status = 1
            continue
        status = max(status, report(problem, task, args.method, outcome, args.draw, p))
    return status


def report(
    problem: Problem, task: Task, method: str, outcome: Outcome, draw: bool, p: Palette
) -> int:
    steps = outcome.steps or ()
    print(
        f"  {method}: {count(len(steps), 'action')}, "
        f"{outcome.expanded:,} states expanded, {outcome.generated:,} generated\n"
    )
    size = max((len(str(step)) for step in steps), default=0)
    for i, step in enumerate(steps, 1):
        print(f"  {i:>3}. {str(step).ljust(size)}  {p.paint('dim', step.sentence)}")
    verdict = validate(problem, facts_of(outcome))
    if draw:
        if not has_towers(problem.domain):
            raise UsageError(f"--draw needs towers of blocks, and {problem.domain.name} has none")
        captions = ["start", *(f"{i}. {step.schema.name}" for i, step in enumerate(steps, 1))]
        print("\n" + strip(film(problem, verdict.states), captions))
    print()
    if not verdict.valid:
        # The planner and the validator read the rules apart, so this is a defect of one of them.
        print(p.paint("bad", f"  The validator refuses the plan: {verdict.wrong}."))
        return 1
    print(
        "  Checked without the planner: each action can happen, and the goal is there at the end."
    )
    if always_shortest(task, method):
        print("  No plan is shorter: this method never gives a longer one for this problem.")
    else:
        print(f"  There may be a shorter plan: {reason(task, method)}")
    return 0


def reason(task: Task, method: str) -> str:
    if method == "goal-count":
        return f"one action can give {task.most_goals} facts of the goal, and the estimate counts {task.most_goals}."
    return "the estimate can be above the number of actions that are left."


# compare


def compare(args: argparse.Namespace, p: Palette) -> int:
    rows, longer = [], False
    for path in args.problems:
        problem = problem_of(path)
        task = ground(problem)
        outcomes = [solve(task, method, args.limit) for method in METHODS]
        lengths = [len(o.steps) for o in outcomes if o.steps is not None]
        row: list[object] = [problem.name, min(lengths) if lengths else "none"]
        for outcome in outcomes:
            if outcome.stopped:
                row.append(f"> {outcome.expanded:,}")
            elif outcome.steps is None or len(outcome.steps) == min(lengths):
                row.append(f"{outcome.expanded:,}")
            else:
                longer = True
                row.append(f"(+{len(outcome.steps) - min(lengths)}) {outcome.expanded:,}")
        if not lengths and any(o.stopped for o in outcomes):
            row[1] = "?"
        rows.append(row)
    print("States expanded by each method\n")
    print(table(["problem", "plan", *METHODS], rows, "<>" + ">" * len(METHODS), p))
    print("\n  plan: the number of actions of the shortest plan found")
    if longer:
        print("  (+1): the method gave a plan with one action more than that")
    return 0


# relax


def relax(args: argparse.Namespace, p: Palette) -> int:
    problem = problem_of(args.problem)
    task = ground(problem)
    print(title(problem, p) + ", with nothing ever deleted\n")
    relaxation = Relaxation(task)
    layers, chosen = relaxation.layers(task.start), relaxation.plan(task.start)
    if layers is None or chosen is None:
        print(f"  The goal is never there: {names(task.hopeless)} cannot become true.")
        return 1
    print(wrapped("  start", [*map(str, problem.start)], 11))
    for i, (new, steps) in enumerate(layers, 1):
        print(p.paint("head", f"\n  round {i}"))
        print(wrapped("    possible", [*map(str, steps)], 14))
        print(wrapped("    new", [str(task.facts[bit]) for bit in bits(new)], 14))
    print(
        f"\n  The goal is there after {count(len(layers), 'round')}: no plan has fewer actions."
        f"\n  A plan without deletes has {count(len(chosen), 'action')}:"
    )
    for i, step in chosen:
        print(f"    round {i}  {step}")
    outcome = solve(task)
    if outcome.steps is not None:
        print(f"  The shortest plan has {len(outcome.steps)}.")
    return 0


# in-turn


def in_turn(args: argparse.Namespace, p: Palette) -> int:
    problem = problem_of(args.problem)
    task = ground(problem)
    goals = tuple(1 << bit for bit in bits(task.goal))
    print(title(problem, p) + ", one fact of the goal at a time\n")
    if task.hopeless:
        print(f"  {why_not(task, Outcome(None, 0))}")
        return 1
    orders = list(permutations(goals)) if len(goals) <= 3 else [goals, goals[::-1]]

    def text(bits_: int) -> str:
        return names(task.facts[i] for i in bits(bits_))

    for order in orders:
        turns, done = measure.one_at_a_time(task, order)
        print(p.paint("head", "  " + ", then ".join(map(text, order))))
        rows = [
            (
                text(turn.goal),
                len(turn.steps),
                "; ".join(map(str, turn.steps)) if len(turn.steps) <= 6 else "...",
                f"undoes {text(turn.broken)}" if turn.broken else "",
            )
            for turn in turns
        ]
        print(table(["for", "actions", "", ""], rows, "<><<", p))
        total = sum(len(turn.steps) for turn in turns)
        end = "" if done else ", and the goal is still not there"
        print(f"  {count(total, 'action')}{end}\n")
    outcome = solve(task)
    if outcome.steps is None:
        print(f"  {why_not(task, outcome)}")
        return 1
    print(f"  With the whole goal in view: {count(len(outcome.steps), 'action')}.")
    return 0


# measure


def measured(args: argparse.Namespace, p: Palette) -> int:
    problem = problem_of(args.problem)
    task = ground(problem)
    try:
        graph = measure.explore(task, args.limit)
    except LimitReached:
        raise UsageError(
            f"{args.problem} has more than {args.limit:,} states; this command visits all of them, "
            "so use a smaller problem or a larger --limit"
        ) from None
    exact = measure.distances(task, graph)
    print(title(problem, p))
    print(f"  {count(len(graph), 'state')}, {len(exact):,} of them with a way to the goal")
    if not exact:
        return 1
    print(f"  the farthest is {count(max(exact.values()), 'action')} from it\n")
    rows = []
    for name, make in HEURISTICS.items():
        q = measure.quality(graph, exact, make(task))
        rows.append((name, f"{100 * q.share:.0f} %", q.too_high, q.worst, q.jumps))
    print(table(["estimate", "of the distance", "too high", "by up to", "jumps"], rows, "<>>>>", p))
    print(
        "\n  of the distance: all the estimates added, over all the true distances added"
        "\n  too high: states whose estimate is above the true distance"
        "\n  jumps: actions along which the estimate falls by more than one"
    )
    return 0


# validate


def validated(args: argparse.Namespace, p: Palette) -> int:
    problem = problem_of(args.problem)
    lines = read(args.plan, lambda path: parse_plan(path.read_text(encoding="utf-8")))
    verdict = validate(problem, [fact for _, fact in lines])
    if verdict.valid:
        print(p.paint("good", f"A plan for {problem.name}, with {count(len(lines), 'action')}."))
        return 0
    if verdict.position is None:
        where = args.plan
    else:
        number, fact = lines[verdict.position]
        where = f"{args.plan}:{number}: {fact}"
    print(p.paint("bad", f"Not a plan for {problem.name}."))
    print(f"  {where}: {verdict.wrong}")
    if verdict.position:
        print(
            "  The state before it: " + names(sorted(verdict.states[-1] - ground(problem).constant))
        )
    return 1


# animate


def animate(args: argparse.Namespace, p: Palette) -> int:
    problem = problem_of(args.problem)
    if not has_towers(problem.domain):
        raise UsageError(f"{problem.domain.name} has no towers of blocks to show; use 'plan'")
    task = ground(problem)
    outcome = solve(task, args.method, args.limit)
    print(title(problem, p))
    if outcome.steps is None:
        print(f"  {p.paint('bad', why_not(task, outcome, args.method))}")
        return 1
    states = validate(problem, facts_of(outcome)).states
    captions = ["start"] + [f"{i}. {step.sentence}" for i, step in enumerate(outcome.steps, 1)]
    size = max(map(len, captions))
    frames = moving(problem, states)
    live = sys.stdout.isatty()
    for i, (step, lines) in enumerate(frames):
        shown = [captions[step].ljust(size), *lines]
        if live and i:
            print(f"\033[{len(shown)}A", end="")
        print(
            "\n".join(f"  {line}" if live else f"  {line}".rstrip() for line in shown), flush=True
        )
        if live:
            time.sleep(args.delay)
        elif i + 1 < len(frames):
            print()
    return 0


# The parser


def seconds(text: str) -> float:
    try:
        value = float(text)
    except ValueError:
        value = -1
    if not 0 <= value <= 60:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number of seconds from 0 to 60")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m strips",
        description=DESCRIPTION,
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    def add(name: str, run: Callable, text: str, *options: str) -> argparse.ArgumentParser:
        command = commands.add_parser(name, help=text, description=text, parents=[common])
        command.set_defaults(run=run)
        if "one" in options:
            command.add_argument("problem", metavar="FILE", help="a .problem file")
        if "many" in options:
            command.add_argument("problems", metavar="FILE", nargs="+", help=".problem files")
        if "method" in options:
            command.add_argument(
                "--method",
                choices=METHODS,
                default=BREADTH_FIRST,
                help="breadth-first search, or A* with that estimate (breadth-first)",
            )
        if "limit" in options:
            command.add_argument(
                "--limit",
                type=whole(1),
                default=LIMIT,
                metavar="N",
                help=f"the most states to expand ({LIMIT})",
            )
        return command

    c = add("show", show, "describe a domain or a problem")
    c.add_argument("file", metavar="FILE", help="a .domain or a .problem file")
    c = add("plan", plan, "find a plan and check it", "many", "method", "limit")
    c.add_argument("--draw", action="store_true", help="draw the towers after each action")
    c.add_argument("--bare", action="store_true", help="print only the actions, to save as a plan")
    add("compare", compare, "the states that each method expands", "many", "limit")
    add("relax", relax, "the rounds and the plan of the problem without deletes", "one")
    add("in-turn", in_turn, "take the facts of the goal one at a time, in every order", "one")
    add(
        "measure",
        measured,
        "the estimates against the true distance of every state",
        "one",
        "limit",
    )
    c = add("validate", validated, "check a plan written in a file", "one")
    c.add_argument("plan", metavar="PLAN", help="a text file with one action per line")
    c = add("animate", animate, "play a plan with the towers of blocks", "one", "method", "limit")
    c.add_argument(
        "--delay", type=seconds, default=0.5, metavar="S", help="seconds between pictures (0.5)"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    palette = Palette(wants_color(args.no_color, sys.stdout))
    try:
        return args.run(args, palette)
    except UsageError as error:
        sys.stdout.flush()
        for line in str(error).splitlines():
            print(f"strips: {line}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
