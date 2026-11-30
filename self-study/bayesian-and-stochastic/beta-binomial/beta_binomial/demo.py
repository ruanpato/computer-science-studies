"""A scripted session: five scenes with invented data, each checked against a closed form.

It stops with exit status 1 at the first check that fails.
"""

from fractions import Fraction
from typing import TextIO

from beta_binomial.beta import Beta, predictive, predictive_pmf, update
from beta_binomial.coverage import METHODS, coverage_curve
from beta_binomial.intervals import clopper_pearson, equal_tailed, highest_density, wald


def play(out: TextIO, style) -> int:
    from beta_binomial.cli import coverage_report, report

    scene = 0

    def title(text: str) -> None:
        nonlocal scene
        scene += 1
        print(style.bold(f"== Scene {scene}. {text}"), file=out)

    def say(text: str) -> None:
        print(f"   {text}", file=out)

    def show(lines: list[str]) -> None:
        for line in lines:
            print(f"   {line}", file=out)
        print(file=out)

    def check(ok: bool, text: str) -> bool:
        print(
            style.green(f"   checked: {text}")
            if ok
            else style.red(f"   FAILED: {text}"),
            file=out,
        )
        print(file=out)
        return ok

    def close(a: float, b: float, tolerance: float = 1e-10) -> bool:
        return abs(a - b) <= tolerance

    title("Sir Pounce, the office cat, and the mugs")
    say(
        "Before watching, the office guessed that Sir Pounce knocks a mug off the desk on about 4 of 10 walks:"
    )
    say(
        "a Beta(4, 6) prior, worth 10 imagined walks. Then he walks across the desk 20 times and breaks 13 mugs."
    )
    print(file=out)
    show(report(Beta(4, 6), 13, 20, 0.95, 0, style))
    posterior = update(Beta(4, 6), 13, 20)
    if not check(
        posterior == Beta(17, 13) and close(posterior.mean, float(Fraction(17, 30))),
        "the posterior is Beta(4 + 13, 6 + 7) = Beta(17, 13), with mean 17/30",
    ):
        return 1

    title("The Sleepy Sloths' goalkeeper stops none of five penalties")
    say(
        "With 0 successes in 5 trials, x / n = 0 and the Wald interval has width 0, as if p = 0 were certain."
    )
    say(
        "The other intervals have closed forms here: a Beta(1, b) has P(p <= t) = 1 - (1 - t)^b."
    )
    print(file=out)
    show(report(Beta(1, 1), 0, 5, 0.95, 0, style))
    posterior = update(Beta(1, 1), 0, 5)
    ok = (
        wald(0, 5).width == 0
        and close(clopper_pearson(0, 5).upper, 1 - 0.025 ** (1 / 5))
        and close(equal_tailed(posterior).upper, 1 - 0.025 ** (1 / 6))
        and close(highest_density(posterior).upper, 1 - 0.05 ** (1 / 6), 1e-8)
    )
    if not check(
        ok,
        "Wald has width 0; Clopper-Pearson ends at 1 - 0.025^(1/5); the posterior Beta(1, 6) has its "
        "equal-tailed interval end at 1 - 0.025^(1/6) and its highest-density one at 1 - 0.05^(1/6)",
    ):
        return 1

    title("Galileu, the rooster, has crowed on each of the 30 mornings so far")
    say(
        "With a uniform prior, how likely is a crow tomorrow? Laplace's rule of succession says (x + 1) / (n + 2)."
    )
    print(file=out)
    show(report(Beta(1, 1), 30, 30, 0.95, 1, style))
    if not check(
        close(predictive_pmf(update(Beta(1, 1), 30, 30), 1, 1), 31 / 32),
        "P(a crow tomorrow) = 31/32 = 0.96875",
    ):
        return 1

    title("Sir Pounce's next 10 walks")
    say(
        "The posterior predictive of the mugs in the next 10 walks is a Beta-Binomial: wider than a binomial,"
    )
    say("because it also carries the doubt about p.")
    print(file=out)
    show(report(Beta(4, 6), 13, 20, 0.95, 10, style)[-12:])
    pmf = predictive(update(Beta(4, 6), 13, 20), 10)
    mean = sum(k * value for k, value in enumerate(pmf))
    if not check(
        close(sum(pmf), 1.0) and close(mean, 10 * 17 / 30),
        "the predictive adds up to 1 and its mean is 10 * 17/30 = 5.666667",
    ):
        return 1

    title("How often does each 95% interval hold the true p, for n = 10?")
    say(
        "Exact coverage sums the binomial distribution over the outcomes whose interval holds p; the number"
    )
    say(
        "in brackets comes from a simulation with seed 2026. Clopper-Pearson never falls below 95%."
    )
    print(file=out)
    show(coverage_report(10, 0.95, 1000, 2026, 4, style))
    rows = coverage_curve(10, [0.2, 0.4, 0.6, 0.8], 0.95, 1000, 2026)
    names = list(METHODS)
    ok = all(row.exact["Clopper-Pearson"] >= 0.95 for row in rows) and all(
        abs(row.simulated[name] - row.exact[name]) <= 0.05
        for row in rows
        for name in names
    )
    if not check(
        ok,
        "Clopper-Pearson covers at least 95% at each p, and each simulation is near the exact value",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
