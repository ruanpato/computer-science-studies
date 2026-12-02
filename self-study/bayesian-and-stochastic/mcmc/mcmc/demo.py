"""A scripted session: seven scenes with invented data, where the draws are checked against the exact answers.

It stops with exit status 1 at the first check that fails.
"""

from typing import TextIO

import numpy as np

from markov.compare import LIMIT
from markov.render import Style, comparison_table
from markov.stationary import balance_gap, by_linear_solve
from mcmc.finite import snacks
from mcmc.models import load_model
from mcmc.report import Plan, comparisons, health, race, sample


def play(out: TextIO, style: Style) -> int:
    from mcmc import cli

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

    def agree(model_name: str, plan: Plan) -> tuple[bool, bool]:
        """Show a run, and say whether its diagnostics are good and whether it agrees with the exact answer."""
        model = load_model(model_name)
        run = sample(model, plan)
        found = comparisons(model, run)
        show([cli.describe(plan, run), "", *cli.health_table(model, run, style)])
        show(comparison_table(found, style))
        good = all(one.good for one in health(model, run))
        return good, all(one.agrees for one in found)

    title("A sampler that never adds up its weights")
    show(cli.balance_report(style))
    chain, target = snacks()
    ok = np.allclose(by_linear_solve(chain.transition), target)
    ok = ok and balance_gap(chain.transition, target) < 1e-15
    if not check(ok, "the chain spends its time in the proportions of the weights"):
        return 1

    title("The posterior that is already known")
    say(
        "13 broken mugs in 20 walks, after a prior of 4 in 10, give Beta(17, 13). Metropolis only sees prior times",
        "likelihood, and has to find the same thing.",
    )
    if not check(
        all(agree("mugs", Plan())),
        f"mean, variance and both ends are within {LIMIT} Monte Carlo errors of the closed form",
    ):
        return 1

    title("How long should a step be?")
    model = load_model("mugs")
    lines = cli.tune_report(model, Plan(draws=2000), (0.05, 0.6, 2.4, 10, 30), style)
    show(lines)
    if not check(
        "scale 2.4" in lines[-1],
        "the best of these accepts about 44 in 100, and neither extreme does well",
    ):
        return 1

    title("Twelve pasteis on a scale")
    say(
        "The mean weight and the variance are unknown, and each one is easy to draw when the other is known. Gibbs",
        "sampling alternates them and rejects nothing.",
    )
    if not check(
        all(agree("pastel", Plan("gibbs"))),
        "the mean follows its Student t and the variance its inverse gamma",
    ):
        return 1

    title("A posterior without a closed form")
    say(
        "How far from the edge is a mug safe? A logistic regression has no conjugate prior. A sum over a grid of",
        "160,801 points is the exact answer here, and with ten parameters it would not be possible.",
    )
    if not check(
        all(agree("shelf", Plan(draws=10_000))),
        "Metropolis agrees with the quadrature in both coefficients",
    ):
        return 1

    title("Three samplers on a narrow ridge")
    ridge = load_model("ridge")
    show(cli.compare_report(ridge, Plan(), style, timed=False))
    results = {one.sampler: one for one in race(ridge, Plan())}
    ok = results["hmc"].effective > 5 * results["gibbs"].effective
    if not check(
        ok and results["gibbs"].effective > results["metropolis"].effective,
        "the same number of draws is worth very different amounts",
    ):
        return 1

    title("Chains that never meet")
    say(
        "Two hills, and steps too small to cross the valley. Each chain alone looks perfect. Only several chains",
        "from different places show the problem, and R-hat is the number that says it.",
    )
    hills = load_model("hills")
    small = sample(hills, Plan(scale=0.3))
    show(cli.health_table(hills, small, style))
    say("Steps of about 12, the distance between the hills, cross it:")
    large = sample(hills, Plan(scale=4, draws=20_000))
    show(cli.health_table(hills, large, style))
    show(comparison_table(comparisons(hills, large), style))
    ok = not health(hills, small)[0].good and health(hills, large)[0].good
    if not check(
        ok and all(one.agrees for one in comparisons(hills, large)),
        "R-hat rejects the small steps, and the large ones agree with the exact answer",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
