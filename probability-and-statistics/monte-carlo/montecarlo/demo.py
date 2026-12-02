"""A scripted session: ten scenes, each one checked against a formula.

It stops with exit status 1 at the first check that fails.
"""

import math
from typing import TextIO

import numpy as np

from markov.compare import LIMIT
from markov.render import Style, comparison_table
from montecarlo import bootstrap, cli, estimate, intervals, limit, report, testing
from montecarlo.distributions import Exponential, Normal, Poisson

SEED = 2026


def near(measured: float, exact: float, error: float) -> bool:
    return abs(measured - exact) <= LIMIT * error


def play(out: TextIO, style: Style) -> int:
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

    def rng() -> np.random.Generator:
        return np.random.default_rng(SEED)

    title("Everything starts from a uniform number")
    say(
        "Sir Pounce breaks 3.2 mugs a week, waits 2 minutes between two of them, and steals pasteis of 120 grams. The three",
        "kinds of number come from the same uniform generator.",
    )
    show(report.draw_report(Poisson(3.2), Poisson(3.2).sample(20_000, rng()), style))
    good = True
    for one in (Normal(), Exponential()):
        draws = one.sample(20_000, rng())
        found = report.moments(one, draws)
        show([report.shape(one), *comparison_table(found, style)])
        good &= all(row.agrees for row in found)
        good &= report.largest_gap(one, draws) <= report.gap_limit(len(draws))
    if not check(good, "the draws have the mean, the variance and the shape of theory"):
        return 1

    title("The mean of many draws looks normal")
    sizes = (1, 2, 5, 30, 200)
    show(report.limit_report("exponential", sizes, 20_000, SEED, style))
    rows = limit.study(Exponential(0.5), (1, 200), 20_000, rng())
    if not check(
        rows[0].distance > 0.15 and rows[1].distance < 0.03,
        "the waits are far from a normal, and the means of 200 waits are close to one",
    ):
        return 1

    title("Unless there is no variance")
    show(report.limit_report("cauchy", (1, 30, 200), 20_000, SEED, style))
    rows = limit.study(limit.source("cauchy")[0], (1, 200), 20_000, rng())
    widths = [limit.quartile_width(row.means) for row in rows]
    if not check(
        abs(widths[1] / widths[0] - 1) < 0.1,
        "the mean of 200 draws is as uncertain as one draw",
    ):
        return 1

    title("How much pastel is left?")
    say(
        "He took two bites, and nobody remembers the formula for what two circles share. Throw crumbs at the tray and count",
        "the ones that land on the pastel.",
    )
    show(report.estimate_report("pastel", (100, 1000, 10_000), 40, SEED, style))
    one = estimate.problem("pastel")
    errors = estimate.errors(one, (100, 10_000), 400, rng())
    ratio = errors[0].measured / errors[1].measured
    if not check(
        8 < ratio < 12.5,
        f"a hundred times the crumbs, and the error is {ratio:.1f} times smaller",
    ):
        return 1

    title("The same points, better spent")
    show(report.race_report(100, 5000, SEED, style))
    found = estimate.race(100, 5000, rng())
    if not check(
        all(0.93 < measured / expected < 1.07 for measured, expected in found.values()),
        "each way has the error that its variance promises",
    ):
        return 1

    title("What 95% confidence means")
    say("Thirty people weigh eight pasteis each, and each one writes an interval.")
    show(report.fan_report(Normal(), 8, 30, 0.95, SEED, style))
    show(report.mean_report(Normal(), (5, 30), 0.95, 20_000, SEED, style))
    covered = intervals.mean_coverage(Normal(), 5, 0.95, 20_000, rng())
    if not check(
        all(near(c.covered, c.exact, c.error) for c in covered)
        and covered[1].exact < 0.9,
        "the t keeps its promise with five values, and the z with a borrowed s does not",
    ):
        return 1

    title("Where the usual interval fails")
    say("One mug in 50 breaks on its own. What do 20 mugs say about that?")
    show(report.proportion_report([(20, 0.02), (1000, 0.5)], 0.95, 20_000, SEED, style))
    wald, wilson, _ = intervals.proportion_coverage(20, 0.02, 0.95, 20_000, rng())
    if not check(
        near(wald.covered, wald.exact, wald.error)
        and wald.exact < 0.34
        and wilson.exact > 0.93,
        "two times in three no mug breaks, and the usual interval says 0, give or take 0",
    ):
        return 1

    title("Pulling the sample by its bootstraps")
    show(report.bootstrap_report(Exponential(), (10,), 0.95, 2000, 999, SEED, style))
    plain, middle, leaning = bootstrap.bootstrap_coverage(
        Exponential(), 10, 0.95, 2000, 999, rng()
    )
    if not check(
        middle.covered < plain.covered < leaning.covered,
        "on lopsided data the bootstrap t covers more than the t, and the percentiles less",
    ):
        return 1

    title("Do these pasteis weigh 120 grams?")
    say("A stall says so. Ten of them were weighed, before the cat arrived.")
    data = np.array(cli.PASTEIS, dtype=float)
    show(report.sample_report(data, 120.0, None, 0.95, "two", style))
    show(report.errors_report(Normal(), (5, 30), 0.05, 20_000, SEED, style))
    show(report.power_report((0.5, 1.0), (10, 30), 0.05, 20_000, SEED, style))
    true = testing.rejections(Normal(), 0.0, 10, 0.05, 20_000, rng())
    false = testing.rejections(Normal(), 0.5, 10, 0.05, 20_000, rng())
    if not check(
        all(near(r.share, r.expected, r.error) for r in (*true, false[0], false[2])),
        "the tests are wrong as often as they say, and see a small difference as often as the formulas say",
    ):
        return 1

    title("Peeking")
    say(
        "Somebody tests after every ten pasteis and stops at the first p-value below 0.05."
    )
    show(report.peeking_report(10, 10, 0.05, 20_000, SEED, style))
    share = float(testing.peeking(range(10, 101, 10), 0.05, 20_000, rng())[-1])
    exact = float(testing.exact_peeking(10, 0.05)[-1])
    if not check(
        near(share, exact, math.sqrt(exact * (1 - exact) / 20_000)),
        f"a test at 5% became one at {100 * exact:.0f}%",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
