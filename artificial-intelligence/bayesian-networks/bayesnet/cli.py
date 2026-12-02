"""The terminal interface: python -m bayesnet."""

import argparse
import os
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

import numpy as np

from bayesnet import exact, library, render, report, separation, theory
from bayesnet.network import Network, NetworkError
from bayesnet.sampling import CHAINS, METHODS, Blocks, check_blocks
from bayesnet.text import dump
from markov.render import Style, table

EXAMPLES = """examples:
  python -m bayesnet query alarm
  python -m bayesnet query alarm Earthquake --given Alarm=yes --samples 50000
  python -m bayesnet steps cat Mood --given Rug=coffee
  python -m bayesnet query lamp --block Upstairs,Downstairs
  python -m bayesnet grow cat
  python -m bayesnet separated alarm Burglary Earthquake --given JohnCalls
  python -m bayesnet explore printer
  python -m bayesnet show my-network.net
"""
HELP = """Name=state    observe something     clear             forget everything
forget Name   take one back         why One Other     are they independent now?
list          the variables         quit              leave"""


def read_evidence(network: Network, pairs: Sequence[str]) -> dict[str, int]:
    """Name=state, as the index of the state."""
    found: dict[str, int] = {}
    for pair in pairs:
        name, equals, state = pair.partition("=")
        if not equals:
            raise NetworkError(f"write the evidence as Name=state, not {pair!r}")
        if name in found:
            raise NetworkError(f"{name} is in the evidence twice")
        found[name] = network.state(name, state)
    return found


def ask(args: argparse.Namespace) -> tuple[Network, str, dict[str, int]]:
    """The network and the question of a command: the ones given, or the usual question of the network."""
    network = library.load(args.network)
    usual = library.QUESTIONS.get(args.network)
    query, pairs = args.query, args.given
    if query is None:
        if usual is None:
            raise NetworkError(
                f"say which variable to ask about: {', '.join(network.names)}"
            )
        query = usual.query
        if pairs is None:
            pairs = [f"{name}={state}" for name, state in usual.evidence.items()]
    evidence = read_evidence(network, pairs or [])
    exact.check_question(network, query, evidence)
    return network, query, evidence


def networks_report(style: Style) -> list[str]:
    lines = []
    for name, usual in library.QUESTIONS.items():
        network = library.load(name)
        evidence = network.evidence(usual.evidence)
        text = render.question(network, usual.query, evidence)
        if len(text) > 90:
            text = f"P({usual.query} | {len(evidence)} observations)"
        lines += [
            style.bold(name) + f": {render.describe(network)}",
            f"    {network.about}",
            f"    asks {text}",
        ]
    return lines


def show_report(network: Network, style: Style) -> list[str]:
    lines = [style.bold(network.name) + f": {render.describe(network)}"]
    lines += [network.about] if network.about else []
    lines += ["", *render.structure(network, style)]
    for name in network.names:
        lines += ["", *render.probability_table(network, name, style)]
    return lines


def query_report(
    network: Network,
    query: str,
    evidence: dict[str, int],
    methods: Sequence[str],
    samples: int,
    seed: int,
    blocks: Blocks,
    style: Style,
) -> list[str]:
    part = exact.relevant(network, query, evidence)
    check_blocks(part, evidence, blocks)
    answer, verdicts = report.compare(
        network, query, evidence, samples, seed, methods, blocks
    )
    lines = [
        style.bold(render.question(network, query, evidence)),
    ]
    lines.append(
        f"P(evidence) = {answer.evidence:.6g}; "
        f"{len(part.names)} of the {len(network.names)} variables matter"
    )
    try:
        slow = exact.enumeration(network, query, evidence)
        gap = float(np.abs(slow.probabilities - answer.probabilities).max())
        lines.append(
            f"enumeration takes {slow.multiplications:,} multiplications and "
            f"elimination {answer.multiplications:,}; they agree within {max(gap, 1e-15):.0e}"
        )
    except NetworkError:
        worlds = network.worlds(exact.hidden_variables(network, query, evidence))
        lines.append(
            f"elimination takes {answer.multiplications:,} multiplications; "
            f"enumeration would visit {worlds:,} worlds for each state"
        )
    states = network[query].states
    if not verdicts:
        return [*lines, "", *render.distribution(states, answer.probabilities)]
    lines += ["", *render.verdict_table(states, answer, verdicts, style)]
    if "gibbs" in methods:
        lines += island_lines(network, query, evidence, blocks, style)
    return lines


def island_lines(
    network: Network, query: str, evidence: dict[str, int], blocks: Blocks, style: Style
) -> list[str]:
    """Whether Gibbs sampling can reach every world, when they are few enough to check."""
    try:
        known = theory.posterior(network, query, evidence)
    except NetworkError:
        return []
    island = theory.islands(known, evidence, blocks)
    count = int(island.max()) + 1
    if count == 1:
        return []
    lines = [
        style.red(
            f"Gibbs sampling cannot reach every world: they form {count} islands, and no update joins them."
        )
    ]
    for k in range(min(count, 4)):
        world = known.worlds[island == k][0]
        share = float(known.probabilities[island == k].sum())
        names = " ".join(
            f"{name}={network[name].states[state]}"
            for name, state in zip(known.hidden, world, strict=True)
        )
        lines.append(f"    island {k + 1}, probability {share:.4f}, with {names}")
    lines.append(
        "    --block One,Other draws variables together, and may build a bridge"
    )
    return lines


def steps_report(
    network: Network, query: str, evidence: dict[str, int], order: str, style: Style
) -> list[str]:
    answer = exact.elimination(network, query, evidence, order)
    part = exact.relevant(network, query, evidence)
    ignored = [name for name in network.names if name not in part.names]
    lines = [style.bold(f"{render.question(network, query, evidence)}, order {order}")]
    if ignored:
        lines.append(f"ignored, below the query and the evidence: {', '.join(ignored)}")
    scopes = [f.given(evidence).names for f in exact.factors_of(part)]
    lines.append("factors: " + ", ".join(render.named(names) for names in scopes))
    for position, step in enumerate(answer.steps, start=1):
        lines += render.step_lines(network, step, position, style)
    lines += [
        f"What is left mentions only {query}. Multiply it, and divide by the sum:",
        *render.distribution(network[query].states, answer.probabilities),
        f"The sum is P(evidence) = {answer.evidence:.6g}.",
        f"{answer.multiplications:,} multiplications, {answer.largest:,} numbers in the largest product.",
    ]
    return lines


def grow_report(
    network: Network,
    query: str,
    evidence: dict[str, int],
    results: Sequence[report.Growth],
    runs: int,
    style: Style,
) -> list[str]:
    truth = float(exact.elimination(network, query, evidence).probabilities[0])
    text = render.question(network, query, evidence)
    lines = [
        style.bold(f"{text}, {network[query].states[0]}: {truth:.6f}"),
        f"root mean square error of {runs} runs, and the standard error of theory",
        "",
        *render.growth_table(results, runs, style),
        "",
        *render.growth_chart(results, style),
        "",
    ]
    best = min(results, key=lambda one: one.expected[-1])
    for one in results:
        if one is not best:
            ratio = (one.expected[-1] / best.expected[-1]) ** 2
            lines.append(
                f"{one.method} needs {ratio:,.1f} times the samples of {best.method} for the same error."
            )
    return lines


def orders_report(
    network: Network,
    query: str,
    evidence: dict[str, int],
    style: Style,
    timed: bool = True,
) -> list[str]:
    trials = report.race_orders(network, query, evidence)
    best = min(trials, key=lambda one: one.multiplications or 2**99)
    return [
        style.bold(render.question(network, query, evidence)),
        *render.order_table(trials, style, timed),
        f"{best.how}: {' '.join(best.order) or 'nothing to eliminate'}",
    ]


def gossip_report(sizes: Sequence[int], style: Style, timed: bool = True) -> list[str]:
    """The same office with more and more colleagues, with the secret eliminated first and last."""
    rows = []
    for size in sizes:
        network, query, evidence = report.gossip_question(size)
        trials = {t.how: t for t in report.race_orders(network, query, evidence)}
        row = [str(size)]
        for how in ("forward", "min-fill"):
            one = trials[how]
            done = one.multiplications is not None
            row.append(f"{one.largest:,}")
            row.append(f"{one.multiplications:,}" if done else "not run")
            if timed:
                row.append(f"{one.seconds * 1e3:.2f} ms" if done else "-")
        rows.append(row)
    half = ["largest", "products"] + ["time"] * timed
    return [
        style.bold("The secret eliminated first (left) and last (right)"),
        *table(["colleagues", *half, *half], rows, style),
    ]


def separated_report(
    network: Network, one: str, other: str, given: Sequence[str], style: Style
) -> list[str]:
    """The trails between two variables, with what closes each one, and the same thing in numbers."""
    for name in (one, other, *given):
        network[name]
    if one == other or one in given or other in given:
        raise NetworkError("name two different variables that are not observed")
    paths = sorted(separation.trails(network, one, other), key=len)
    known = f" given {', '.join(given)}" if given else ""
    lines = [] if paths else ["no trail joins them"]
    for path in paths[:12]:
        reason = separation.closed_by(network, path, given)
        mark = style.red("closed") if reason else style.green("open  ")
        drawn = separation.draw(network, path)
        lines.append(f"{mark}  {drawn}" + f": {reason}" * bool(reason))
    if len(paths) > 12:
        lines.append(f"and {len(paths) - 12} longer trails")
    if separation.separated(network, one, other, given):
        text = f"{one} and {other} are independent{known}, whatever the tables say."
    else:
        text = f"{one} and {other} may depend on each other{known}."
    lines.append(style.bold(text))
    gap = dependence(network, one, other, given)
    if gap is not None:
        lines.append(
            f"With these tables, learning {other} moves {one} by at most {gap:.3g}."
        )
    return lines


def dependence(
    network: Network, one: str, other: str, given: Sequence[str]
) -> float | None:
    """The largest change of P(one | given) when `other` becomes known, over every state of them; None when there are
    too many combinations to try."""
    names = [*given, other]
    if network.worlds(names) > 200:
        return None
    largest = 0.0
    for states in np.ndindex(*(network.size(name) for name in names)):
        evidence = dict(zip(names, states, strict=True))
        try:
            after = exact.elimination(network, one, evidence).probabilities
        except exact.ImpossibleEvidence:
            continue
        del evidence[other]
        before = exact.elimination(network, one, evidence).probabilities
        largest = max(largest, float(np.abs(after - before).max()))
    return largest if largest > 1e-12 else 0.0


def explore(network: Network, source: TextIO, out: TextIO, style: Style) -> int:
    """A prompt that keeps the evidence and shows what it does to every variable."""
    evidence: dict[str, int] = {}

    def show(lines: Sequence[str]) -> None:
        print("\n".join(lines), file=out)

    def show_beliefs(known: dict[str, int]) -> None:
        show(render.belief_lines(network, report.beliefs(network, known), known, style))

    print(f"{style.bold(network.name)}: {network.about}", file=out)
    show_beliefs(evidence)
    print(HELP, file=out)
    while True:
        print(style.bold("> "), end="", file=out, flush=True)
        line = source.readline()
        if not source.isatty():
            print(line.strip(), file=out)
        words = line.split()
        if not line or words in (["quit"], ["exit"], ["q"]):
            return 0
        changed = dict(evidence)
        try:
            match words:
                case []:
                    continue
                case ["list"]:
                    show(render.structure(network, style))
                    continue
                case ["why", one, other]:
                    known = tuple(evidence)
                    show(separated_report(network, one, other, known, style))
                    continue
                case ["clear"]:
                    changed = {}
                case ["forget", name]:
                    if name not in evidence:
                        raise NetworkError(f"{name} is not observed")
                    del changed[name]
                case _ if all("=" in word for word in words):
                    changed |= read_evidence(network, words)
                case _:
                    print(HELP, file=out)
                    continue
            show_beliefs(changed)
            evidence = changed
        except NetworkError as error:
            print(style.red(f"{error}."), file=out)


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m bayesnet",
        description="Bayesian networks from scratch: exact answers, and three samplers that approach them.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)
    known = ", ".join(library.QUESTIONS)

    def command(name: str, text: str, default: str = "") -> argparse.ArgumentParser:
        added = commands.add_parser(name, help=text, description=text)
        if default:
            added.add_argument(
                "network",
                nargs="?",
                default=default,
                help=f"{known}, or the path of a file; default {default}",
            )
        return added

    def asks(name: str, text: str, default: str) -> argparse.ArgumentParser:
        added = command(name, text, default)
        added.add_argument(
            "query",
            nargs="?",
            help="the variable to ask about; each network here has a usual question",
        )
        added.add_argument(
            "--given", nargs="*", metavar="NAME=STATE", help="the evidence"
        )
        return added

    def seeded(added: argparse.ArgumentParser) -> None:
        added.add_argument("--seed", type=int, default=2026, help="default 2026")

    command("networks", "the networks and the usual question of each one")
    show = command(
        "show", "the variables, the arrows and the tables of a network", "alarm"
    )
    show.add_argument(
        "--as",
        dest="form",
        choices=("tables", "text", "mermaid"),
        default="tables",
        help="tables to read, the text format, or a Mermaid drawing",
    )
    query = asks("query", "the exact answer and the one of each sampler", "alarm")
    query.add_argument(
        "--method",
        choices=("all", "exact", *METHODS),
        default="all",
        help="default all",
    )
    query.add_argument("--samples", type=int, default=20_000, help="default 20000")
    query.add_argument(
        "--block",
        action="append",
        default=[],
        metavar="ONE,OTHER",
        help="variables that Gibbs sampling draws together; may be repeated",
    )
    seeded(query)
    steps = asks("steps", "variable elimination, one factor at a time", "alarm")
    steps.add_argument(
        "--order", choices=exact.ORDERS, default="min-fill", help="default min-fill"
    )
    grow = asks("grow", "the error of each sampler as the samples grow", "alarm")
    grow.add_argument(
        "--counts",
        type=int,
        nargs="+",
        default=[100, 300, 1000, 3000, 10_000],
        help="numbers of samples",
    )
    grow.add_argument(
        "--runs", type=int, default=40, help="runs of each sampler, default 40"
    )
    grow.add_argument(
        "--mermaid", action="store_true", help="print the chart in Mermaid"
    )
    seeded(grow)
    asks("orders", "what the order of elimination costs", "printer")
    gossip = command("gossip", "a bad order of elimination on a growing office")
    gossip.add_argument(
        "--sizes",
        type=int,
        nargs="+",
        default=[4, 8, 12, 16, 20, 40],
        help="numbers of colleagues",
    )
    apart = command("separated", "conditional independence read from the arrows")
    apart.add_argument("network", help=f"{known}, or the path of a file")
    apart.add_argument("one", help="a variable")
    apart.add_argument("other", help="another one")
    apart.add_argument(
        "--given", nargs="*", default=[], metavar="NAME", help="what is observed"
    )
    command("explore", "observe things and watch every belief change", "alarm")
    plot = command("plot", "write the SVG charts, with matplotlib")
    plot.add_argument("--out", default="build/plots", help="default build/plots")
    seeded(plot)
    command("demo", "a scripted session that checks each scene")
    return parser.parse_args(argv)


def check_numbers(args: argparse.Namespace) -> None:
    limits = {"samples": (1, 2_000_000), "seed": (0, 2**63), "runs": (2, 1000)}
    for name, (low, high) in limits.items():
        value = getattr(args, name, None)
        if value is not None and not low <= value <= high:
            raise NetworkError(
                f"--{name} must be between {low} and {high:,}, not {value}"
            )
    counts = getattr(args, "counts", [])
    if counts and (min(counts) < 1 or len(set(counts)) < 2):
        raise NetworkError("--counts needs two or more different numbers above 0")
    if counts and max(counts) * args.runs > 4_000_000:
        raise NetworkError(
            f"{args.runs} runs of {max(counts):,} samples are too many to keep; use fewer of either"
        )
    if any(not 1 <= size <= 99 for size in getattr(args, "sizes", [])):
        raise NetworkError("--sizes must be between 1 and 99")


def run(args: argparse.Namespace, source: TextIO, out: TextIO, style: Style) -> int:
    check_numbers(args)
    if args.command == "networks":
        lines = networks_report(style)
    elif args.command == "show":
        network = library.load(args.network)
        if args.form == "tables":
            lines = show_report(network, style)
        else:
            text = dump(network) if args.form == "text" else render.mermaid(network)
            lines = [text.rstrip()]
    elif args.command == "query":
        question = ask(args)
        methods = {"all": METHODS, "exact": ()}.get(args.method, (args.method,))
        if "gibbs" in methods and args.samples < 8 * CHAINS:
            raise NetworkError(
                f"Gibbs sampling needs --samples {8 * CHAINS} or more, not {args.samples}"
            )
        blocks = [text.split(",") for text in args.block]
        lines = query_report(*question, methods, args.samples, args.seed, blocks, style)
    elif args.command == "steps":
        lines = steps_report(*ask(args), args.order, style)
    elif args.command == "grow":
        question, counts = ask(args), sorted(set(args.counts))
        results = report.growth(*question, counts, args.runs, args.seed)
        if args.mermaid:
            title = f"{question[0].name}, {args.runs} runs of each sampler"
            lines = [render.growth_mermaid(results, title)]
        else:
            lines = grow_report(*question, results, args.runs, style)
    elif args.command == "orders":
        lines = orders_report(*ask(args), style)
    elif args.command == "gossip":
        lines = gossip_report(args.sizes, style)
    elif args.command == "separated":
        network = library.load(args.network)
        lines = separated_report(network, args.one, args.other, args.given, style)
    elif args.command == "explore":
        return explore(library.load(args.network), source, out, style)
    else:
        try:
            from bayesnet.plots import write_plots
        except ImportError:
            print(
                "The charts need matplotlib, which is not installed. "
                "Install it with 'pip install matplotlib', or run the command in the container.",
                file=out,
            )
            return 3
        paths = write_plots(Path(args.out), args.seed)
        lines = [f"wrote {path.as_posix()}" for path in paths]
    print("\n".join(lines), file=out)
    return 0


def main(
    argv: Sequence[str] | None = None,
    out: TextIO = sys.stdout,
    source: TextIO = sys.stdin,
) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from bayesnet.demo import play

        return play(out, style)
    try:
        return run(args, source, out, style)
    except NetworkError as error:
        print(f"{error}.", file=out)
        return 2
