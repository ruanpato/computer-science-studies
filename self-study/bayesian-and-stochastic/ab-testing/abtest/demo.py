"""A scripted session: eight scenes, each one checked.

It stops with exit status 1 at the first check that fails.
"""

import math
from typing import TextIO

import numpy as np

from abtest import looks, posterior, report, ztest
from abtest.analysis import analyse
from abtest.counts import CASES, UNIFORM
from abtest.looks import Plan
from markov.compare import LIMIT
from markov.render import Style

SEED = 2026


def near(measured: float, exact: float, error: float) -> bool:
    return abs(measured - exact) <= LIMIT * error


def play(out: TextIO, style: Style) -> int:
    scene = 0
    plan = Plan()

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

    ferry = CASES["ferry"]
    title("Two signs at the pier")
    say(
        "Captain Nestor has two signs. Each one was seen by 200 people, and the capybara on the second one seems to help."
    )
    show(report.full_report(*ferry.counts, plan, 100_000, SEED, style, ferry))
    one = analyse(*ferry.counts)
    if not check(
        one.verdicts() == {"z test": "nobody", "posterior": "nobody", "loss": "B"},
        "the test and the posterior wait for more people, and the loss already takes the capybara",
    ):
        return 1

    title("One probability, three roads")
    say("Draw two rates many times and count, add up an integral, or add up a sum.")
    draws = (1000, 100_000)
    show(report.prob_report(*ferry.counts, UNIFORM, draws, SEED, style))
    drawn = one.by_draws(100_000, SEED)
    summed = posterior.by_sum(*one.posteriors)
    if not check(
        near(drawn.value, one.better, drawn.error) and abs(summed - one.better) < 1e-10,
        "the draws agree within their error, and the integral and the sum to ten decimals",
    ):
        return 1

    title("Four questions of Vila Sossego, three rules")
    for case in CASES.values():
        print(f"   {case.name}: {case.question}", file=out)
    print(file=out)
    show(report.cases_report(plan, style))
    says = {name: analyse(*case.counts).verdicts() for name, case in CASES.items()}
    if not check(
        all(word["z test"] == word["posterior"] for word in says.values())
        and all(word["loss"] != "nobody" for word in says.values())
        and set(says["choir"].values()) == {"A"},
        "the test and the posterior agree on the four, and the loss rule always chooses, even between two equal soups",
    ):
        return 1

    title("What the village already believed")
    show(report.prior_report(*ferry.counts, plan, None, style))
    sure = [
        analyse(*ferry.counts, Plan(prior=prior)).better
        for prior in report.PRIORS.values()
    ]
    if not check(
        abs(sure[0] - sure[1]) < 0.002 and sure[1] > sure[2] > sure[3] > sure[4] > 0.5,
        "two vague priors say the same, and the more a prior is worth, the less 400 people change it",
    ):
        return 1

    title("A false alarm, once")
    say("Now the two signs are the same sign. Nobody should win.")
    show(report.size_report((20, 200, 1000), (0.02, 0.12), 0.05, 20_000, SEED, style))
    exact = ztest.exact_size(1000, 0.12, 0.05)
    share = ztest.simulated_size(1000, 0.12, 0.05, 20_000, np.random.default_rng(SEED))
    if not check(
        abs(exact - 0.05) < 0.002
        and near(share, exact, math.sqrt(exact * (1 - exact) / 20_000)),
        f"with 1000 people each, a test at 5% is wrong {100 * exact:.1f}% of the time",
    ):
        return 1

    title("The captain looks at the counts after every 50 people")
    show(report.looks_report(plan, 0.12, 20_000, SEED, style))
    alarms = looks.exact_equal(plan, 0.12)
    found = looks.simulate(
        plan,
        looks.equal_rates(0.12, 20_000),
        np.random.default_rng(SEED),
        looks.tables(plan),
    )
    if not check(
        all(
            near(found[name].by_look()[-1], p, math.sqrt(p * (1 - p) / 20_000))
            for name, p in ((name, float(alarms[name][-1])) for name in alarms)
        )
        and alarms["z test"][-1] > 0.2
        and alarms["posterior"][-1] > 0.2,
        "twenty looks find a winner between two equal signs about one time in four, by the test and by the posterior",
    ):
        return 1

    title("What the posterior does promise")
    show(report.worlds_report(plan, 20_000, SEED, style))
    wide, wrong, right = (
        report.world_runs(plan, world, prior, 20_000, np.random.default_rng(SEED))
        for world, prior in report.WORLDS.values()
    )
    if not check(
        all(
            runs[name].calibration(name).agrees and runs[name].promise(name).agrees
            for runs in (wide, right)
            for name in runs
        ),
        "with the right prior, what it claims at the stop is true, however many the looks",
    ):
        return 1

    title("And who pays when the prior is wrong")
    say(
        "The uniform prior finds a sign of 5% and one of 80% as likely as two signs of 12%. The signs of the village are all",
        "near 12%. One look at the end, and then a hundred looks:",
    )
    gaps = []
    for step, count in ((1000, 1), (10, 100)):
        runs = report.world_runs(
            Plan(step, count),
            report.HARBOUR,
            UNIFORM,
            20_000,
            np.random.default_rng(SEED),
        )["posterior"]
        seen = runs.calibration("posterior")
        gaps.append(seen.exact - seen.simulated)
        print(
            f"   looks {count:>3}: {seen.exact:.3f} claimed, {seen.simulated:.3f} right",
            file=out,
        )
    print(file=out)
    if not check(
        not wrong["posterior"].calibration("posterior").agrees
        and gaps[1] > 5 * gaps[0] > 0,
        "the claims are too high, and the more often somebody looks, the more",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
