"""The terminal interface: python -m markov chains | stationary | pagerank | search | ruin | absorb | walk |
poisson | plot | demo."""

import argparse
import os
import sys
from collections.abc import Sequence
from typing import TextIO

import numpy as np

from markov import absorbing, pagerank, poisson, ruin, stationary, walks
from markov.chain import (
    Chain,
    chain_names,
    classes,
    concentrated,
    load_chain,
    mermaid,
    period,
)
from markov.compare import Comparison, mean, proportion
from markov.render import (
    Style,
    bars,
    comparison_table,
    matrix_table,
    number,
    strip,
    table,
)

EXAMPLES = """examples:
  python -m markov chains elevator --mermaid
  python -m markov stationary cat --steps 200000
  python -m markov pagerank brejo --damping 0.5
  python -m markov search capivaras no lago --weight 1
  python -m markov ruin --start 8 --goal 20 --p 0.47
  python -m markov absorb paperwork
  python -m markov walk --dimension 3
  python -m markov poisson --rate 4 --hours 500
"""


def describe(chain: Chain) -> str:
    """The classes of a chain, whether the chain leaves them, and the period of the ones that it does not."""
    parts = []
    for members, closed in classes(chain.transition):
        names = ", ".join(chain.states[i] for i in members)
        if closed:
            loops = period(chain.transition, members)
            kind = "closed, aperiodic" if loops == 1 else f"closed, period {loops}"
        else:
            kind = "left for good some day"
        parts.append(f"{{{names}}} {kind}")
    return "; ".join(parts)


def chains_report(names: Sequence[str], style: Style) -> list[str]:
    lines: list[str] = []
    for name in names:
        chain = load_chain(name)
        lines += [*([""] if lines else []), style.bold(name), chain.about, ""]
        lines += matrix_table(chain, style)
        lines += ["", f"classes: {describe(chain)}"]
    return lines


def stationary_comparisons(
    chain: Chain, steps: int, rng: np.random.Generator, start: int
) -> tuple[np.ndarray, list[Comparison]]:
    """A trajectory, and the share of it spent in each state beside the stationary distribution."""
    pi = stationary.by_linear_solve(chain.transition)
    path = chain.simulate(steps, rng, start)
    shares = stationary.frequencies(path, len(chain))
    errors = stationary.frequency_errors(chain.transition, pi, steps)
    rows = zip(chain.states, pi, shares, errors, strict=True)
    return path, [Comparison(s, float(p), float(f), float(e)) for s, p, f, e in rows]


def stationary_report(
    chain: Chain, steps: int, seed: int, start: int, style: Style
) -> list[str]:
    pi = stationary.by_linear_solve(chain.transition)
    origin = concentrated(len(chain), start)
    lines = [f"classes: {describe(chain)}", ""]
    lines.append(
        style.bold(f"The distribution after t steps from {chain.states[start]}")
    )
    rows = []
    for t in (0, 1, 2, 4, 8, 16, 32):
        now = chain.after(t, origin)
        distance = stationary.total_variation(now, pi)
        rows.append((str(t), *(f"{p:.6f}" for p in now), number(distance)))
    rows.append(("pi", *(f"{p:.6f}" for p in pi), ""))
    lines += table(("t", *chain.states, "distance"), rows, style)
    lines.append("")
    power = stationary.by_power_iteration(chain.transition, origin)
    if power.converged:
        gap = np.abs(power.distribution - pi).max()
        lines.append(
            f"Power iteration stops after {len(power.changes)} steps, {gap:.1e} from the linear solve."
        )
    else:
        lazy = stationary.by_power_iteration(chain.transition, origin, lazy=True)
        gap = np.abs(lazy.distribution - pi).max()
        lines += [
            style.red(
                f"Power iteration never settles: the last of {len(power.changes):,} steps still changed "
                f"{power.changes[-1]:.3g}."
            ),
            f"With a coin toss before each step it stops after {len(lazy.changes)}, {gap:.1e} from the linear solve.",
        ]
    modulus = stationary.second_modulus(chain.transition)
    balanced = stationary.balance_gap(chain.transition, pi) < 1e-12
    lines += [
        f"Second largest modulus of an eigenvalue: {number(modulus)}.",
        f"Detailed balance: {'yes' if balanced else 'no'}.",
        "",
    ]
    path, comparisons = stationary_comparisons(
        chain, steps, np.random.default_rng(seed), start
    )
    lines.append(
        style.bold(f"The share of {steps:,} steps in each state, with seed {seed}")
    )
    lines += [strip(path, chain.states), "", *comparison_table(comparisons, style)]
    return lines


def pagerank_report(
    graph: pagerank.Graph,
    damping: float,
    pages: Sequence[str],
    clicks: int,
    seed: int,
    style: Style,
) -> list[str]:
    jump = pagerank.teleport_to(graph, pages)
    ranking = pagerank.pagerank(graph, damping, jump)
    chain = pagerank.surfer(graph, damping, jump)
    exact = stationary.by_linear_solve(chain.transition)
    path = chain.simulate(clicks, np.random.default_rng(seed), int(jump.argmax()))
    shares = stationary.frequencies(path, len(graph))
    errors = stationary.frequency_errors(chain.transition, exact, clicks)
    order = sorted(range(len(graph)), key=lambda i: (-ranking.scores[i], i))
    target = ", ".join(pages) if pages else "any page"
    lines = [
        f"{len(graph)} pages, {len(graph.sources)} links, damping {damping:g}, teleport to {target}",
        "",
    ]
    rows = [
        (
            graph.pages[i],
            f"{ranking.scores[i]:.5f}",
            str(graph.in_links[i]),
            str(graph.out_links[i]),
            "#" * round(30 * ranking.scores[i] / ranking.scores[order[0]]),
        )
        for i in order
    ]
    width = max(len(row[-1]) for row in rows)
    rows = [(*row[:-1], f"{row[-1]:<{width}}") for row in rows]
    lines += table(("page", "PageRank", "links in", "links out", ""), rows, style)
    gap = np.abs(ranking.scores - exact).max()
    state = "stops" if ranking.converged else "gave up"
    lines += [
        "",
        f"Power iteration over the links {state} after {len(ranking.changes)} rounds.",
        f"It is {gap:.1e} from the linear solve of the whole matrix.",
        "",
        style.bold(f"A surfer who clicks {clicks:,} times, with seed {seed}"),
    ]
    lines += comparison_table(
        [
            Comparison(
                graph.pages[i], float(exact[i]), float(shares[i]), float(errors[i])
            )
            for i in order
        ],
        style,
    )
    return lines


def search_report(query: str, weight: float, damping: float, style: Style) -> list[str]:
    from markov.search import gazette_index, search

    graph = pagerank.load_graph("brejo")
    scores = pagerank.pagerank(graph, damping).scores
    index = gazette_index()
    hits = search(index, graph, scores, query, weight)
    if not hits:
        return ["No act has a word of the query."]
    before = {
        hit.act: place
        for place, hit in enumerate(search(index, graph, scores, query, 0), 1)
    }
    rows = [
        (
            hit.act,
            f"{hit.bm25:.3f}",
            f"{hit.pagerank:.4f}",
            f"{hit.link_score:+.3f}",
            f"{hit.score:.3f}",
            str(before[hit.act]),
        )
        for hit in hits
    ]
    header = ("act", "BM25", "PageRank", "links", "score", "place by BM25")
    return table(header, rows, style)


def ruin_comparisons(
    p: float, start: int, goal: int, games: int, rng: np.random.Generator
) -> tuple[list[Comparison], np.ndarray]:
    """The formulas beside the games. The variance of the bets comes from the fundamental matrix."""
    ruined, bets = ruin.play(p, start, goal, games, rng)
    variance = 0.0
    if 0 < start < goal:
        ends = absorbing.absorption(ruin.ruin_chain(p, goal))
        variance = float(ends.variance[ends.transient.index(start)])
    return [
        proportion("P(ruin)", ruin.ruin_probability(p, start, goal), ruined),
        mean("bets", ruin.expected_bets(p, start, goal), bets, max(variance, 0.0)),
    ], bets


def ruin_report(
    p: float, start: int, goal: int, games: int, seed: int, style: Style
) -> list[str]:
    ruin.check(p, start, goal)
    lines = [
        f"From {start} coins to {goal} or to nothing, winning each bet of 1 coin with probability {p:g}.",
        "",
    ]
    comparisons, bets = ruin_comparisons(
        p, start, goal, games, np.random.default_rng(seed)
    )
    lines.append(style.bold(f"{games:,} games, with seed {seed}"))
    lines += comparison_table(comparisons, style)
    lines += ["", f"The longest game took {bets.max():,} bets.", ""]
    picked = sorted({round(goal * k / 10) for k in range(11)} | {start})
    lines.append(style.bold("From other purses, by the formulas"))
    values = [ruin.ruin_probability(p, coins, goal) for coins in picked]
    drawn = bars([""] * len(picked), values, width=30)
    rows = [
        (
            str(coins),
            f"{value:.5f}",
            f"{ruin.expected_bets(p, coins, goal):,.1f}",
            f"{bar.strip():<30}",
        )
        for coins, value, bar in zip(picked, values, drawn, strict=True)
    ]
    lines += table(("coins", "P(ruin)", "bets", ""), rows, style)
    return lines


def absorb_comparisons(
    chain: Chain, start: int, trips: int, rng: np.random.Generator
) -> list[Comparison]:
    exact = absorbing.absorption(chain)
    if start not in exact.transient:
        raise ValueError(
            f"a trip from {chain.states[start]} is already over; start from "
            + ", ".join(chain.states[i] for i in exact.transient)
        )
    row = exact.transient.index(start)
    last, steps = absorbing.simulate(chain, start, trips, rng)
    found = [
        proportion(
            f"ends in {chain.states[j]}", float(exact.ends[row, column]), last == j
        )
        for column, j in enumerate(exact.absorbing)
    ]
    found.append(
        mean("steps", float(exact.steps[row]), steps, float(exact.variance[row]))
    )
    return found


def absorb_report(
    chain: Chain, start: int, trips: int, seed: int, style: Style
) -> list[str]:
    exact = absorbing.absorption(chain)
    inside = [chain.states[i] for i in exact.transient]
    ends = [chain.states[i] for i in exact.absorbing]
    lines = [style.bold("Expected visits, N = (I - Q)^-1, and what follows from them")]
    rows = [
        (
            name,
            *(f"{v:.4f}" for v in exact.visits[k]),
            f"{exact.steps[k]:.4f}",
            *(f"{v:.4f}" for v in exact.ends[k]),
        )
        for k, name in enumerate(inside)
    ]
    header = ("from", *inside, "steps", *(f"P({end})" for end in ends))
    lines += table(header, rows, style)
    comparisons = absorb_comparisons(chain, start, trips, np.random.default_rng(seed))
    title = f"{trips:,} trips from {chain.states[start]}, with seed {seed}"
    return [*lines, "", style.bold(title), *comparison_table(comparisons, style)]


def walk_comparisons(
    dimension: int, steps: int, count: int, rng: np.random.Generator
) -> list[Comparison]:
    """The share of walks back by each time, and how many returns each one had."""
    at_origin = walks.origin_probabilities(dimension, steps // 2)
    back_by = walks.first_return_probabilities(at_origin).cumsum()
    first, returns = walks.simulate(dimension, steps, count, rng)
    moments = sorted({2, 10, 100, 1000, steps} & set(range(2, steps + 1)))
    found = [
        proportion(
            f"back by step {step:,}",
            float(back_by[step // 2]),
            (first > 0) & (first <= step),
        )
        for step in moments
    ]
    found.append(
        mean(f"returns in {steps:,} steps", float(at_origin[1:].sum()), returns)
    )
    return found


def walk_report(
    dimension: int, steps: int, count: int, seed: int, style: Style
) -> list[str]:
    comparisons = walk_comparisons(dimension, steps, count, np.random.default_rng(seed))
    grid = ("a line", "a grid", "a grid in space")[dimension - 1]
    title = f"{count:,} walks of {steps:,} steps on {grid}, with seed {seed}"
    return [style.bold(title), *comparison_table(comparisons, style)]


def poisson_comparisons(
    rate: float,
    duration: float,
    width: float,
    rng: np.random.Generator,
) -> tuple[list[Comparison], np.ndarray, np.ndarray]:
    """Counts and gaps beside theory, with the counts of the windows and the gaps themselves."""
    times = poisson.arrivals(rate, duration, rng)
    if len(times) < 20:
        raise ValueError(
            f"only {len(times)} arrivals; use a longer time or a higher rate"
        )
    seen = poisson.counts(times, duration, width)
    gaps = np.diff(times, prepend=0.0)
    m = rate * width
    # The variance of a sample variance s^2 of n Poisson counts is (m + 3 m^2) / n - m^2 (n - 3) / (n (n - 1)).
    n = len(seen)
    spread = []
    if n > 3:
        error = ((m + 3 * m * m) / n - m * m * (n - 3) / (n * (n - 1))) ** 0.5
        spread = [
            Comparison("variance of the counts", m, float(np.var(seen, ddof=1)), error)
        ]
    instants = rng.uniform(times[0], times[-1], 4000)
    wait, around = poisson.waits(times, instants)
    return (
        [
            Comparison(
                "arrivals",
                rate * duration,
                float(len(times)),
                (rate * duration) ** 0.5,
            ),
            mean("arrivals in a window", m, seen, m),
            *spread,
            mean("gap", 1 / rate, gaps, 1 / rate**2),
            proportion("gap above its mean", float(np.exp(-1.0)), gaps > 1 / rate),
            inspected("wait from a random instant", 1 / rate, wait, len(times)),
            inspected("gap around that instant", 2 / rate, around, len(times)),
        ],
        seen,
        gaps,
    )


def inspected(name: str, exact: float, values: np.ndarray, arrivals: int) -> Comparison:
    """An average over random instants of one trajectory, which has two sources of error.

    The instants are one. The trajectory is the other, because several instants may fall in the same gap. Over every
    instant of it, the average gap is the sum of g^2 over the sum of g, and the average wait is half of that. For n
    exponential gaps the variance of both ratios is 2 exact^2 / n, by the delta method.
    """
    variance = float(values.var(ddof=1)) / len(values) + 2 * exact**2 / arrivals
    return Comparison(name, exact, float(values.mean()), variance**0.5)


def poisson_report(
    rate: float, hours: float, width: float, seed: int, style: Style
) -> list[str]:
    poisson.check(rate, hours)
    comparisons, seen, gaps = poisson_comparisons(
        rate, hours, width, np.random.default_rng(seed)
    )
    title = f"{rate:g} arrivals an hour for {hours:g} hours, with seed {seed}"
    lines = [style.bold(title), *comparison_table(comparisons, style), ""]
    by_count = np.bincount(seen)
    expected = len(seen) * poisson.poisson_pmf(rate * width, len(by_count) - 1)
    lines.append(
        style.bold(
            f"{len(seen):,} windows of {width:g} h by how many arrivals they had ('|' is the Poisson probability)"
        )
    )
    lines += bars([str(k) for k in range(len(by_count))], by_count, expected)
    lines.append("")
    distance = poisson.ks_distance(poisson.exponential_cdf(rate, np.sort(gaps)))
    tests = [
        (
            "gaps, Kolmogorov-Smirnov distance",
            f"{distance:.5f}",
            f"{poisson.ks_p_value(distance, len(gaps)):.3f}",
        )
    ]
    try:
        groups = poisson.grouped(by_count, rate * width)
    except ValueError:
        groups = None
    if groups:
        value = poisson.chi_square(*groups)
        freedom = len(groups[0]) - 1
        tests.append(
            (
                f"counts, chi-square with {freedom} degrees of freedom",
                f"{value:.3f}",
                f"{poisson.chi_square_tail(value, freedom):.3f}",
            )
        )
    lines += table(("test against theory", "statistic", "p"), tests, style)
    lines.append(
        "A p below 0.001 would say that the arrivals are not the Poisson process they should be."
    )
    return lines


def parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m markov",
        description="Markov chains, random walks and the Poisson process: each one simulated, beside its exact result.",
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--no-color", action="store_true", help="print without colours")
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, text: str) -> argparse.ArgumentParser:
        return commands.add_parser(name, help=text, description=text)

    def option(
        added: argparse.ArgumentParser, name: str, default: float | str, text: str
    ) -> None:
        added.add_argument(
            f"--{name}",
            type=type(default),
            default=default,
            help=f"{text}, default {default}",
        )

    known = ", ".join(chain_names())
    chains = command(
        "chains", "the chains that come with the program, and their classes"
    )
    chains.add_argument("chain", nargs="?", help=f"one of {known}, or a .json file")
    chains.add_argument(
        "--mermaid", action="store_true", help="print the transition diagram in Mermaid"
    )
    long_run = command("stationary", "where a chain spends its time, in three ways")
    long_run.add_argument(
        "chain", nargs="?", default="cat", help=f"{known} or a .json file, default cat"
    )
    option(long_run, "steps", 100_000, "steps of the trajectory")
    rank = command("pagerank", "PageRank of a link graph, and a surfer who clicks")
    rank.add_argument(
        "graph",
        nargs="?",
        default="brejo",
        help=f"{', '.join(pagerank.graph_names())} or a text file, default brejo",
    )
    option(rank, "damping", 0.85, "the share of moves that follow a link")
    rank.add_argument(
        "--to",
        nargs="+",
        default=[],
        metavar="PAGE",
        help="teleport only to these pages, which ranks the graph from their point of view",
    )
    option(rank, "clicks", 100_000, "moves of the simulated surfer")
    find = command("search", "BM25 plus PageRank on the acts of the gazette of Brejo")
    find.add_argument("query", nargs="+", help="words in Portuguese")
    option(find, "weight", 1.0, "what the links weigh in the score; 0 is BM25 alone")
    option(find, "damping", 0.85, "the share of moves that follow a link")
    gambler = command("ruin", "the gambler's ruin, by formula and game by game")
    option(gambler, "start", 3, "coins in the purse")
    option(gambler, "goal", 10, "coins that end the game")
    option(gambler, "p", 0.5, "the probability of winning a bet")
    option(gambler, "games", 20_000, "games to play")
    absorb = command("absorb", "where a chain ends and after how many steps")
    absorb.add_argument(
        "chain",
        nargs="?",
        default="paperwork",
        help="a chain with states it never leaves",
    )
    option(absorb, "trips", 20_000, "trips to simulate")
    for added in (long_run, absorb):
        added.add_argument(
            "--start", help="the first state, default the first one listed"
        )
    walk = command("walk", "random walks on a grid and their returns to the origin")
    option(walk, "dimension", 2, "1, 2 or 3")
    option(walk, "steps", 1000, "steps of each walk")
    option(walk, "walks", 10_000, "walks to simulate")
    process = command(
        "poisson", "arrivals at random times: their gaps and their counts"
    )
    option(process, "rate", 4.0, "arrivals in an hour")
    option(process, "hours", 1000.0, "how long to watch")
    option(process, "window", 1.0, "hours of each window where arrivals are counted")
    plot = command("plot", "write the SVG charts, with matplotlib")
    option(plot, "out", "build/plots", "folder of the charts")
    for added in (long_run, rank, gambler, absorb, walk, process, plot):
        option(added, "seed", 2026, "seed of the draws")
    command("demo", "a scripted session that checks each scene")
    return parser.parse_args(argv)


def check_numbers(args: argparse.Namespace) -> None:
    for name in ("steps", "clicks", "games", "trips", "walks"):
        value = getattr(args, name, None)
        if value is not None and value < 2:
            raise ValueError(f"--{name} must be at least 2, not {value}")
    if getattr(args, "seed", 0) < 0:
        raise ValueError(f"--seed must be 0 or more, not {args.seed}")


def first_state(chain: Chain, name: str | None) -> int:
    return 0 if name is None else chain.index(name)


def report(args: argparse.Namespace, style: Style) -> list[str]:
    match args.command:
        case "chains":
            names = [args.chain] if args.chain else chain_names()
            if args.mermaid:
                return [mermaid(load_chain(name)) for name in names]
            return chains_report(names, style)
        case "stationary":
            chain = load_chain(args.chain)
            start = first_state(chain, args.start)
            return stationary_report(chain, args.steps, args.seed, start, style)
        case "pagerank":
            graph = pagerank.load_graph(args.graph)
            return pagerank_report(
                graph, args.damping, args.to, args.clicks, args.seed, style
            )
        case "search":
            return search_report(" ".join(args.query), args.weight, args.damping, style)
        case "ruin":
            return ruin_report(
                args.p, args.start, args.goal, args.games, args.seed, style
            )
        case "absorb":
            chain = load_chain(args.chain)
            start = first_state(chain, args.start)
            return absorb_report(chain, start, args.trips, args.seed, style)
        case "walk":
            return walk_report(args.dimension, args.steps, args.walks, args.seed, style)
        case _:
            return poisson_report(args.rate, args.hours, args.window, args.seed, style)


def main(argv: Sequence[str] | None = None, out: TextIO = sys.stdout) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    style = Style(not args.no_color and not os.environ.get("NO_COLOR") and out.isatty())
    if args.command == "demo":
        from markov.demo import play

        return play(out, style)
    try:
        check_numbers(args)
        if args.command == "plot":
            try:
                from markov.plots import write_plots
            except ImportError:
                print(
                    "The charts need matplotlib, which is not installed. "
                    "Install it with 'pip install matplotlib', or run the command in the container.",
                    file=out,
                )
                return 3
            for path in write_plots(args.out, args.seed):
                print(f"wrote {path.as_posix()}", file=out)
            return 0
        print("\n".join(report(args, style)), file=out)
    except ValueError as error:
        print(f"{error}.", file=out)
        return 2
    return 0
