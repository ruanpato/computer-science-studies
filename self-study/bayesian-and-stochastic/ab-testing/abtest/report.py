"""What each command prints, as lines of text."""

from collections.abc import Sequence
from itertools import pairwise

import numpy as np

from abtest import looks, posterior, ztest
from abtest.analysis import LEVEL, Analysis, analyse
from abtest.counts import CASES, UNIFORM, Case, Counts
from abtest.looks import RULES, Plan, label
from beta_binomial.beta import Beta
from markov.compare import Comparison, proportion
from markov.render import Style, bars, comparison_table, number, table

# What Vila Sossego knows from other signs, soups and bells: about 12 people in 100 say yes, and rarely more than 16.
HARBOUR = Beta(60, 440)
PRIORS = {
    "uniform": UNIFORM,
    "Jeffreys": Beta(0.5, 0.5),
    "a hint": Beta(6, 44),
    "harbour": HARBOUR,
    "stubborn": Beta(1200, 8800),
}
# The true rates are drawn from the first one, and the analysis uses the second one.
WORLDS = {
    "the prior is right, and wide": (UNIFORM, UNIFORM),
    "the prior is wrong: the rates are close to each other": (HARBOUR, UNIFORM),
    "the same rates, with the right prior": (HARBOUR, HARBOUR),
}


def named(prior: Beta) -> str:
    return f"Beta({prior.a:g}, {prior.b:g})"


def span(ends: tuple[float, float]) -> str:
    return f"{ends[0]:+.4f} to {ends[1]:+.4f}"


def often(share: float) -> str:
    """A probability as a count of 1000."""
    count = round(1000 * share)
    if count < 1:
        return "less than 1 time"
    return f"about {count} time{'s' if count > 1 else ''}"


def chance(p: float) -> str:
    """Four decimals, without ever saying that something is impossible or certain."""
    if 0 < p < 0.0001:
        return "<0.0001"
    if 0.9999 < p < 1:
        return ">0.9999"
    return f"{p:.4f}"


def cases_report(plan: Plan, style: Style) -> list[str]:
    """Each invented case in a row, with what the three rules say."""
    rows = []
    for case in CASES.values():
        one = analyse(*case.counts, plan)
        rows.append(
            (
                case.name,
                *map(str, case.counts),
                chance(one.better),
                *(number(loss) for loss in one.losses),
                chance(one.test.p_value),
                *one.verdicts().values(),
            )
        )
    header = ("", "A", "B", "P(B > A)", "loss of A", "loss of B", "p-value", *RULES)
    rules = "; ".join(label(name, plan) for name in RULES)
    return [
        *table(header, rows, style),
        "",
        f"The rules: {rules}.",
        "The loss of A is what is lost, on average, by keeping A: the mean of B - A where B is better, and 0 elsewhere.",
    ]


def difference_bars(one: Analysis, steps: int = 12) -> list[str]:
    """The posterior of B - A as a histogram. 0 is the end of a bar, so each bar favours one variant alone."""
    gap = one.difference()
    low = min(gap.mean - 3.5 * gap.sd, 0.0)
    high = max(gap.mean + 3.5 * gap.sd, 0.0)
    width = (high - low) / steps
    first, last = int(np.floor(low / width)), int(np.ceil(high / width))
    edges = [width * k for k in range(first, last + 1)]
    edges = sorted({min(max(edge, -1.0), 1.0) for edge in edges})
    heights = np.diff([gap.cdf(edge) for edge in edges])
    labels = [
        f"{left:+.3f} to {right:+.3f} {'B' if left >= 0 else 'A'}"
        for left, right in pairwise(edges)
    ]
    return bars(labels, list(heights))


def full_report(
    A: Counts,
    B: Counts,
    plan: Plan,
    draws: int,
    seed: int,
    style: Style,
    case: Case | None = None,
) -> list[str]:
    """All that is known about two variants, and how to read it."""
    one = analyse(A, B, plan)
    lines = []
    if case:
        lines += [
            style.bold(case.question),
            *(f"  {name}: {text}" for name, text in zip("AB", case.texts, strict=True)),
            "",
        ]
    rows = [
        (
            name,
            str(seen),
            f"{seen.rate:.4f}",
            named(after),
            f"{after.mean:.4f}",
            f"{after.sd:.4f}",
            f"{after.ppf((1 - LEVEL) / 2):.4f} to {after.ppf((1 + LEVEL) / 2):.4f}",
        )
        for name, seen, after in zip("AB", one.counts, one.posteriors, strict=True)
    ]
    header = ("", "counts", "rate", "posterior", "mean", "sd", "95% interval")
    lines += [
        style.bold(f"The two rates, from the prior {named(plan.prior)}"),
        *table(header, rows, style),
        "",
        style.bold("The difference B - A, and which variant it favours"),
        *difference_bars(one),
        "",
        *table(
            ("", "centre", "95% interval"),
            [
                (
                    "credible, from the posterior",
                    f"{one.difference().mean:+.4f}",
                    span(one.credible()),
                ),
                (
                    "confidence, from the counts",
                    f"{B.rate - A.rate:+.4f}",
                    span(one.confidence()),
                ),
            ],
            style,
        ),
        "",
        style.bold("Is B better?"),
    ]
    drawn = one.by_draws(draws, seed)
    ways = [
        ("P(B > A) by quadrature", f"{one.better:.6f}"),
        (
            f"P(B > A) by {draws:,} draws",
            f"{drawn.value:.6f}, give or take {drawn.error:.6f}",
        ),
        ("expected loss of keeping A", number(one.losses[0])),
        ("expected loss of keeping B", number(one.losses[1])),
        ("z of the two-proportion test", f"{one.test.z:+.4f}"),
        ("p-value, two sides", chance(one.test.p_value)),
    ]
    lines += [*(f"{name:<32}{value}" for name, value in ways), ""]
    lines += [style.bold("How to read it"), *reading(one), ""]
    lines += [style.bold("Who wins, after one look")]
    for name, winner in one.verdicts().items():
        paint = style.dim if winner == "nobody" else style.green
        lines.append(f"  {label(name, plan):<24}{paint(winner)}")
    return lines


def reading(one: Analysis) -> list[str]:
    better, (loss_a, loss_b), p = one.better, one.losses, one.test.p_value
    winner, loss = ("B", loss_b) if loss_b <= loss_a else ("A", loss_a)
    return [
        f"- P(B > A) = {chance(better)}: if the prior is right, B has the higher rate with this probability. It does not say by",
        "  how much, and it is a statement about these counts with this prior.",
        f"- Keep {winner}, and {number(1000 * loss)} yes are lost in every 1000 people, on average: none where {winner} is the better",
        "  one, and the difference where it is not. A small loss may also mean that the two are nearly the same.",
        f"- p-value = {chance(p)}: with two equal rates, {often(p)} in 1000 the counts would be at least this far apart.",
        "  It is not the probability that the rates are equal, and 1 - p is not the probability that B is better.",
        "- The credible interval holds the difference with probability 0.95, given the prior. The confidence interval comes",
        "  from a recipe that holds the true difference in about 95% of the experiments, when the counts are not small.",
    ]


def prob_report(
    A: Counts, B: Counts, prior: Beta, draws: Sequence[int], seed: int, style: Style
) -> list[str]:
    """P(B > A) and the losses by every road."""
    posteriors = A.posterior(prior), B.posterior(prior)
    exact = posterior.by_quadrature(*posteriors)
    rng = np.random.default_rng(seed)
    lines = [style.bold(f"P(B > A) for {A} and {B}, prior {named(prior)}")]
    lines.append(f"{'quadrature in the logit':<32}{exact:.12f}")
    if float(posteriors[1].a).is_integer():
        lines.append(
            f"{'sum of positive terms':<32}{posterior.by_sum(*posteriors):.12f}"
        )
    found = []
    for count in draws:
        one = posterior.by_draws(*posteriors, count, rng)
        error = float(np.sqrt(exact * (1 - exact) / count))
        found.append(Comparison(f"{count:,} draws", exact, one.value, error))
    lines += ["", *comparison_table(found, style), ""]
    closed = posterior.expected_losses(*posteriors)
    summed = posterior.losses_by_quadrature(*posteriors)
    drawn = posterior.loss_by_draws(*posteriors, max(draws), rng)
    rows = [
        (
            f"keeping {name}",
            f"{c:.10f}",
            f"{s:.10f}",
            f"{d.value:.7f}",
            f"{d.error:.7f}",
        )
        for name, c, s, d in zip("AB", closed, summed, drawn, strict=True)
    ]
    header = ("", "closed form", "quadrature", f"{max(draws):,} draws", "std. error")
    return [*lines, style.bold("Expected loss"), *table(header, rows, style)]


def prior_report(
    A: Counts, B: Counts, plan: Plan, extra: Beta | None, style: Style
) -> list[str]:
    """The same counts with several priors, the same one for both variants."""
    priors = dict(PRIORS)
    if extra:
        priors["yours"] = extra
    rows = []
    for name, prior in priors.items():
        seen = Plan(plan.step, plan.looks, plan.alpha, plan.sure, plan.care, prior)
        one = analyse(A, B, seen)
        verdicts = one.verdicts()
        rows.append(
            (
                name,
                named(prior),
                f"{prior.a + prior.b:g}",
                f"{one.difference().mean:+.4f}",
                chance(one.better),
                number(one.losses[0]),
                number(one.losses[1]),
                verdicts["posterior"],
                verdicts["loss"],
            )
        )
    header = (
        "",
        "prior",
        "worth",
        "mean B - A",
        "P(B > A)",
        "loss of A",
        "loss of B",
        "posterior",
        "loss",
    )
    test = ztest.z_test(A, B)
    return [
        style.bold(f"{A} and {B} with several priors"),
        *table(header, rows, style),
        "",
        "Worth: how many people the prior counts as, in each variant. The more it is worth, the more it pulls both rates to",
        "the same place, and the smaller the difference looks.",
        f"The z test has no prior, and says p = {chance(test.p_value)} whatever is believed.",
    ]


def size_report(
    sizes: Sequence[int],
    rates: Sequence[float],
    alpha: float,
    runs: int,
    seed: int,
    style: Style,
) -> list[str]:
    """How often the z test rejects after one look, when the two rates are equal."""
    rng = np.random.default_rng(seed)
    found = []
    for rate in rates:
        for size in sizes:
            exact = ztest.exact_size(size, rate, alpha)
            share = ztest.simulated_size(size, rate, alpha, runs, rng)
            error = float(np.sqrt(exact * (1 - exact) / runs))
            found.append(
                Comparison(f"rate {rate:g}, {size} people each", exact, share, error)
            )
    return [
        style.bold(f"Equal rates, one look: how often p < {alpha:g}, in {runs:,} runs"),
        *comparison_table(found, style),
        "",
        f"The level is a promise for large counts. With few people saying yes the counts are so coarse that the share misses {alpha:g}.",
    ]


def some_looks(count: int) -> list[int]:
    """The looks that go in a table, counted from 1."""
    return [k for k in (1, 2, 3, 5, 10, 20, 50, 100) if k < count] + [count]


def looks_report(
    plan: Plan, rate: float, runs: int, seed: int, style: Style
) -> list[str]:
    """The share of the runs with a declared winner, when there is none."""
    rng = np.random.default_rng(seed)
    exact = looks.exact_equal(plan, rate)
    found = looks.simulate(plan, looks.equal_rates(rate, runs), rng, looks.tables(plan))
    lines = [
        style.bold(
            f"Both rates are {rate:g}. {runs:,} runs, a look after every {plan.step} people in each variant"
        )
    ]
    for name in RULES:
        rows = [
            proportion(
                f"{k} look{'s' if k > 1 else ''}, {plan.step * k} people each",
                float(min(max(exact[name][k - 1], 0.0), 1.0)),
                (found[name].stopped > 0) & (found[name].stopped <= k),
            )
            for k in some_looks(plan.looks)
        ]
        lines += [
            "",
            f"Declared a winner: {label(name, plan)}",
            *comparison_table(rows, style),
        ]
    z, sure, cheap = (exact[name] for name in RULES)
    return [
        *lines,
        "",
        f"One look at the z test is wrong {100 * z[0]:.1f}% of the time, and {plan.looks} looks {100 * z[-1]:.1f}%. The posterior does not escape:",
        f"{100 * sure[0]:.1f}% after one look and {100 * sure[-1]:.1f}% after all. It never promised a rate of false alarms.",
        f"The loss rule declares somebody {100 * cheap[-1]:.2f}% of the time. With equal rates the choice costs nothing, and cost is all it counts.",
    ]


def world_runs(
    plan: Plan, world: Beta, prior: Beta, runs: int, rng: np.random.Generator
) -> dict[str, looks.Runs]:
    """The rates are drawn from `world`, and the analysis starts from `prior`."""
    seen = Plan(plan.step, plan.looks, plan.alpha, plan.sure, plan.care, prior)
    rates = looks.drawn_rates(world, runs, rng)
    return looks.simulate(seen, rates, rng, looks.tables(seen))


def worlds_report(plan: Plan, runs: int, seed: int, style: Style) -> list[str]:
    """What was claimed when the rules stopped, and what was true."""
    rng = np.random.default_rng(seed)
    lines = [
        style.bold(
            f"{runs:,} runs with two rates drawn for each, up to {plan.looks} looks, one after every {plan.step} people"
        )
    ]
    for text, (world, prior) in WORLDS.items():
        found = world_runs(plan, world, prior, runs, rng)
        rows = []
        for name in RULES:
            one = found[name]
            sure, promise = one.calibration(name), one.promise(name)
            rows.append(
                (
                    label(name, plan),
                    f"{one.declared.mean():.4f}",
                    f"{one.stopped[one.declared].mean() * plan.step:.0f}",
                    f"{sure.exact:.4f}",
                    f"{sure.simulated:.4f}",
                    f"{sure.distance:.1f}",
                    number(promise.exact),
                    number(promise.simulated),
                    f"{promise.distance:.1f}",
                )
            )
        header = (
            "",
            "declared",
            "people",
            "claimed",
            "right",
            "apart",
            "promised loss",
            "real loss",
            "apart",
        )
        lines += [
            "",
            style.bold(f"{text[0].upper()}{text[1:]}"),
            f"The rates come from {named(world)}, and the analysis starts from {named(prior)}.",
            *table(header, rows, style),
        ]
    return [
        *lines,
        "",
        "Claimed: the mean, over the runs that stopped, of the probability that the choice is the better one. Right: how often",
        "it was. Apart: in standard errors. With the right prior the two agree whatever the rule and however many the looks.",
        "With the wrong one they do not.",
    ]
