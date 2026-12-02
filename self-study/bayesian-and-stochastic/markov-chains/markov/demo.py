"""A scripted session: eight scenes with invented data, where each simulation is checked against its exact result.

It stops with exit status 1 at the first check that fails.
"""

from typing import TextIO

import numpy as np

from markov import absorbing, pagerank, ruin, stationary, walks
from markov.chain import concentrated, load_chain
from markov.compare import LIMIT
from markov.render import Style, comparison_table, matrix_table

SEED = 2026


def play(out: TextIO, style: Style) -> int:
    from markov import cli

    scene = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)

    def say(*texts: str) -> None:
        for text in texts:
            print(f"   {text}", file=out)
        print(file=out)

    def show(lines: list[str]) -> None:
        for line in lines:
            print(f"   {line}".rstrip(), file=out)
        print(file=out)

    def check(ok: bool, text: str) -> bool:
        paint = style.green if ok else style.red
        print(paint(f"   {'checked' if ok else 'FAILED'}: {text}"), file=out)
        print(file=out)
        return bool(ok)

    rng = np.random.default_rng(SEED)

    title("Where does Sir Pounce spend his day?")
    say(
        "What the office cat does in the next hour depends only on what he does now. That is a Markov chain.",
    )
    cat = load_chain("cat")
    show(matrix_table(cat, style))
    say(
        "The stationary distribution is the share of the day that one more hour does not change. A linear solve gives",
        "it, and a cat followed for 100,000 hours should agree.",
    )
    pi = stationary.by_linear_solve(cat.transition)
    _, comparisons = cli.stationary_comparisons(cat, 100_000, rng, 0)
    show(comparison_table(comparisons, style))
    ok = np.allclose(pi @ cat.transition, pi) and all(one.agrees for one in comparisons)
    if not check(
        ok, f"one more hour changes nothing, and the cat agrees within {LIMIT} errors"
    ):
        return 1

    title("It does not matter how the day begins")
    say("From a nap or from a broken mug, the distance to the stationary distribution:")
    rows = []
    for t in (0, 1, 2, 4, 8):
        distances = [
            stationary.total_variation(cat.after(t, concentrated(len(cat), i)), pi)
            for i in (0, 3)
        ]
        rows.append(
            f"after {t} hours   nap {distances[0]:.6f}   mug {distances[1]:.6f}"
        )
    show(rows)
    if not check(
        max(distances) < 1e-4, "after 8 hours both distances are below 0.0001"
    ):
        return 1

    title("The elevator that never settles")
    elevator = load_chain("elevator")
    say(
        "The elevator of the town hall of Brejo always moves one floor, so it is on an even floor at every second",
        "stop. The power iteration goes round forever. A coin toss before each move breaks the rhythm and",
        "keeps the stationary distribution.",
    )
    start = concentrated(4, 0)
    plain = stationary.by_power_iteration(elevator.transition, start, limit=1000)
    lazy = stationary.by_power_iteration(elevator.transition, start, lazy=True)
    floors = stationary.by_linear_solve(elevator.transition)
    show(
        [
            f"1,000 steps without the coin: the last one still changes {plain.changes[-1]:.3f}",
            f"with the coin, {len(lazy.changes)} steps: "
            + "  ".join(
                f"{s} {p:.4f}"
                for s, p in zip(elevator.states, lazy.distribution, strict=True)
            ),
        ]
    )
    ok = not plain.converged and np.allclose(lazy.distribution, floors, atol=1e-10)
    if not check(
        ok, "the lazy elevator ends at 1/6, 1/3, 1/3, 1/6, like the linear solve"
    ):
        return 1

    title("Which act of the gazette matters most?")
    say(
        "The acts of Brejo cite each other. A reader follows a citation 85 times in 100, and otherwise opens any act.",
        "PageRank is the share of the time that this reader spends on each one.",
    )
    graph = pagerank.load_graph("brejo")
    ranking = pagerank.pagerank(graph)
    best = np.argsort(-ranking.scores)[:5]
    show([f"{graph.pages[i]}  {ranking.scores[i]:.5f}" for i in best])
    exact = stationary.by_linear_solve(pagerank.surfer(graph).transition)
    ok = np.allclose(ranking.scores, exact, atol=1e-10)
    if not check(ok, "the iteration over the links equals the stationary distribution"):
        return 1

    title("PageRank in a search")
    say("The same query with BM25 alone, and with the citations added to the score:")
    show(cli.search_report("capivaras no lago", 0.0, 0.85, style))
    lines = cli.search_report("capivaras no lago", 1.0, 0.85, style)
    show(lines)
    if not check(
        lines[1].startswith("B-01"),
        "the decree that other acts cite goes from second to first",
    ):
        return 1

    title("Captain Quindim bets his last three coins")
    say(
        "He wants ten. The game is fair, and he still loses everything 7 times in 10. The rule is 1 - 3/10, and the",
        "expected number of bets is 3 * 7 = 21.",
    )
    comparisons, _ = cli.ruin_comparisons(0.5, 3, 10, 20_000, rng)
    show(comparison_table(comparisons, style))
    game = absorbing.absorption(ruin.ruin_chain(0.5, 10))
    row = game.transient.index(3)
    ok = np.isclose(game.ends[row, 0], 0.7) and np.isclose(game.steps[row], 21)
    if not check(
        ok and all(one.agrees for one in comparisons),
        "the formula, the fundamental matrix and 20,000 games agree",
    ):
        return 1

    title("A drunk duck finds the pond, a drunk bird may not")
    say(
        "Random walks from the origin. On a line and on a plane they come back sooner or later. In space only about a",
        "third of them ever do.",
    )
    ok = True
    for dimension, place in ((1, "On a line"), (2, "On a plane"), (3, "In space")):
        found = cli.walk_comparisons(dimension, 1000, 5000, rng)
        show([place, *comparison_table(found, style)])
        ok = ok and all(one.agrees for one in found)
    at_origin = walks.origin_probabilities(3, 1000)
    back = walks.first_return_probabilities(at_origin).sum()
    if not check(
        ok and 0.33 < back < 0.341,
        f"simulated and exact agree; in space, {back:.3f} of the walks are back within 2,000 steps",
    ):
        return 1

    title("Capybaras cross Central Avenue")
    say(
        "Four an hour on average, each one when it pleases. The gaps should be exponential, the counts Poisson, and",
        "whoever arrives at random should wait a whole average gap, not half of one.",
    )
    comparisons, _, _ = cli.poisson_comparisons(4.0, 1000.0, 1.0, rng)
    show(comparison_table(comparisons, style))
    if not check(
        all(one.agrees for one in comparisons),
        "gaps, counts and waits agree with the Poisson process",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
