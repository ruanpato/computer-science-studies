"""The reports of the terminal interface."""

import math
from collections.abc import Sequence
from fractions import Fraction
from statistics import median, quantiles

from comparison import pitfall
from comparison.analysis import Analysis, Pair, analyse, exponent
from comparison.experiment import Experiment, log_ratios, percent
from comparison.friedman import critical_difference
from comparison.text import Style, box, table
from comparison.wilcoxon import exact_p, normal_p, shift, signed_ranks

LEAST_GAP = 0.1  # the left end of the axes, in per cent


def count(number: int, thing: str) -> str:
    return f"{number:,} {thing}{'' if number == 1 else 's'}"


def five_numbers(values: Sequence[float]) -> tuple[float, float, float, float, float]:
    first, middle, third = quantiles(values, n=4, method="inclusive")
    return min(values), first, middle, third, max(values)


def plan_report(experiment: Experiment, style: Style) -> list[str]:
    plan = experiment.plan
    sizes = sorted({one.cities for one in experiment.instances})
    kinds = sorted({one.kind for one in experiment.instances})
    total = len(plan.instances) * len(plan.techniques) * plan.runs
    rows = [
        [
            "instances",
            (
                f"{len(plan.instances)}: {' and '.join(kinds)}, of "
                f"{', '.join(map(str, sizes))} cities"
            ),
        ],
        ["techniques", ", ".join(plan.techniques)],
        ["budget", f"{plan.budget:,} cost computations for each run"],
        [
            "runs",
            (
                f"{plan.runs} of each technique on each instance, with the seeds 1 to "
                f"{plan.runs}; {total:,} in all"
            ),
        ],
        [
            "observation",
            f"the {plan.summary} cost of the runs of a technique on an instance",
        ],
        [
            "first test",
            f"Friedman, on {len(plan.instances)} rows of {len(plan.techniques)}",
        ],
        [
            "then",
            (
                "Wilcoxon's signed ranks for each pair, exact and with two sides, zeros by "
                f"{plan.zeros.capitalize()}'s rule"
            ),
        ],
        ["correction", f"Holm, over the {math.comb(len(plan.techniques), 2)} pairs"],
        ["level", f"{plan.level:g}"],
    ]
    least = Fraction(2, 2 ** len(plan.instances))
    return [
        style(
            "bold",
            "The experiment, as experiment/plan.toml fixed it before the first run",
        ),
        *(f"  {name:<12} {text}" for name, text in rows),
        "",
        (
            f"  {len(plan.instances)} pairs can give a p-value as small as {exponent(least)}. The smallest level "
            f"of Holm is {exponent(plan.level / math.comb(len(plan.techniques), 2))}."
        ),
    ]


def ranks_report(experiment: Experiment, style: Style) -> list[str]:
    found = analyse(experiment)
    whole = found.friedman
    summaries = experiment.summaries()
    rows = []
    for who in found.techniques:
        place = experiment.techniques.index(who)
        first = sum(row[place] == min(row) for row in summaries)
        _, low, middle, high, _ = five_numbers(experiment.gaps(who))
        rows.append(
            [
                who,
                f"{found.mean_ranks[who]:.2f}",
                str(first),
                f"{middle:,.2f}%",
                f"{low:,.2f}% to {high:,.2f}%",
            ]
        )
    names = ["technique", "mean rank", "best on", "median gap", "middle half"]
    return [
        style("bold", f"The {len(rows)} techniques on {whole.blocks} instances"),
        *table(names, rows, style),
        "",
        "  The gap is how far the median run of an instance is above the lower bound of it. The shortest tour",
        "  is somewhere between, so the gap to it is smaller.",
        "",
        (
            f"  Friedman: statistic {whole.statistic:.2f} with {len(rows) - 1} degrees of freedom, "
            f"p = {exponent(whole.p)}, Kendall's W = {whole.agreement:.2f}."
        ),
        "  "
        + (
            "The techniques do not all do equally well."
            if whole.p <= found.level
            else "Nothing says that some technique does better than another."
        ),
    ]


def longer(pair: Pair) -> tuple[str, str]:
    """How much longer the tours of the worse technique are: the estimate and the interval."""
    estimate = f"{percent(-pair.shift.estimate):,.2f}%"
    if pair.shift.interval is None:
        return estimate, "no interval"
    low, high = pair.shift.interval
    return estimate, f"{percent(-high):,.2f} to {percent(-low):,.2f}"


def pairs_report(experiment: Experiment, style: Style) -> list[str]:
    found = analyse(experiment)
    rows, colours = [], []
    for pair in found.pairs:
        wins, ties, losses = pair.wins
        rows.append(
            [
                pair.better,
                pair.worse,
                f"{wins}-{ties}-{losses}",
                f"{min(pair.ranks.plus, pair.ranks.minus):g}",
                exponent(pair.p),
                exponent(pair.adjusted),
                f"{pair.effect:+.2f}",
                *longer(pair),
                "yes" if pair.different else "not shown",
            ]
        )
        colours.append("" if pair.different else "dim")
    names = [
        "better rank",
        "worse rank",
        "w-t-l",
        "W",
        "p",
        "Holm",
        "effect",
        "longer",
        "interval, %",
        "differ",
    ]
    different = sum(pair.different for pair in found.pairs)
    return [
        style(
            "bold",
            f"The {len(rows)} pairs, by Wilcoxon's signed ranks with Holm's correction",
        ),
        *table(names, rows, style, 2, colours),
        "",
        f"  {different} of the {len(rows)} pairs differ at the level {found.level:g} of the whole family.",
        "  w-t-l    on how many instances the first one is shorter, as long and longer",
        "  effect   the rank-biserial correlation: +1 is shorter everywhere, 0 is neither",
        "  longer   how much longer the tours of the second one are, by the estimate of Hodges and Lehmann;",
        f"           the {len(rows)} intervals hold together with probability {1 - found.level:g} or more",
    ]


def pair_report(
    experiment: Experiment, one: str, other: str, style: Style
) -> list[str]:
    if one == other:
        raise ValueError(f"{one} against itself says nothing; choose two techniques")
    plan = experiment.plan
    columns = list(zip(*experiment.summaries(), strict=True))
    left, right = (columns[plan.techniques.index(who)] for who in (one, other))
    ratios = log_ratios(left, right)
    found = signed_ranks(ratios, plan.zeros)
    order = sorted(range(len(ratios)), key=lambda i: abs(ratios[i]))
    rows = [
        [
            plan.instances[i],
            f"{left[i]:,g}",
            f"{right[i]:,g}",
            f"{percent(ratios[i]):+.2f}%",
            f"{found.ranks[i]:g}" if ratios[i] > 0 else "",
            f"{found.ranks[i]:g}" if ratios[i] < 0 else "",
        ]
        for i in order
    ]
    names = ["instance", one, other, "ratio", f"{one} longer", f"{one} shorter"]
    family = analyse(experiment).pair(one, other)
    move = shift(ratios)
    assert move.interval
    return [
        style(
            "bold",
            f"{one} against {other}, instance by instance, from the smallest difference up",
        ),
        *table(names, rows, style),
        "",
        f"  The ranks add up to {found.plus:g} where {one} is longer and to {found.minus:g} where it is shorter."
        + (
            f" {count(found.zeros, 'instance')} had the same median: ranked, and without a sign."
            if found.zeros
            else ""
        ),
        f"  p = {exponent(exact_p(found))} exactly, and {exponent(normal_p(found))} by the normal approximation.",
        f"  With the other pairs, Holm makes it {exponent(family.adjusted)}: "
        + ("they differ." if family.different else "a difference was not shown."),
        f"  The tours of {one} are {abs(percent(move.estimate)):.2f}% {'longer' if move.estimate > 0 else 'shorter'} than those of {other}.",
        f"  Alone, the 95% interval goes from {percent(move.interval[0]):+.2f}% to {percent(move.interval[1]):+.2f}%.",
    ]


def signs_report(values: Sequence[Fraction], zeros: str, style: Style) -> list[str]:
    """The test for differences that were typed."""
    found = signed_ranks(values, zeros)
    rows = [
        [
            str(value),
            f"{rank:g}" if rank else "none",
            "+" if value > 0 else "-" if value < 0 else "",
        ]
        for value, rank in zip(found.differences, found.ranks, strict=True)
    ]
    p = exact_p(found)
    used = sum(rank > 0 for rank in found.ranks)
    move = shift([float(value) for value in values])
    ends = (
        f"from {move.interval[0]:g} to {move.interval[1]:g}"
        if move.interval
        else "impossible with so few pairs"
    )
    return [
        style(
            "bold",
            f"Wilcoxon's signed ranks for {count(len(values), 'difference')}, zeros by {zeros}",
        ),
        *table(["difference", "rank", "sign"], rows, style),
        "",
        f"  The ranks add up to {found.plus:g} with a plus and {found.minus:g} with a minus.",
        (
            f"  Of the 2^{used} = {2**used:,} ways to give them signs, {p * 2**used} are as far apart: "
            f"p = {p} = {exponent(p)}."
        ),
        f"  effect {found.effect:+.2f}; shift {move.estimate:g}, 95% interval {ends}",
    ]


def diagram_report(experiment: Experiment, style: Style) -> list[str]:
    found = analyse(experiment)
    ranks = found.mean_ranks
    apart = critical_difference(len(ranks), found.friedman.blocks, found.level)
    changed = sum(
        pair.different != (abs(ranks[pair.better] - ranks[pair.worse]) >= apart)
        for pair in found.pairs
    )
    return [
        style(
            "bold",
            "The mean ranks, with a line under techniques that were not shown to differ",
        ),
        *draw_ranks(found),
        "",
        "  Wilcoxon's signed ranks with Holm's correction, the plan:",
        *draw_groups(found, None),
        "",
        f"  The test of Nemenyi, for which mean ranks differ when they are {apart:.2f} apart or more:",
        *draw_groups(found, apart),
        "",
        *(f"  {ranks[who]:>5.2f}  {who}" for who in found.techniques),
        "",
        f"  The two tests do not agree about {count(changed, 'pair')} of {len(found.pairs)}. The second one looks only at",
        "  the ranks among all the techniques, and not at how long the tours are.",
    ]


DIAGRAM_WIDTH = 72


def place(rank: float, last: int) -> int:
    return round((rank - 1) / (last - 1) * (DIAGRAM_WIDTH - 1))


def draw_ranks(found: Analysis) -> list[str]:
    last = len(found.techniques)
    numbers, axis, marks = ([fill] * DIAGRAM_WIDTH for fill in " - ")
    for rank in range(1, last + 1):
        numbers[place(rank, last)] = str(rank % 10)
        axis[place(rank, last)] = "+"
    for who in found.techniques:
        marks[place(found.mean_ranks[who], last)] = "*"
    return ["  " + "".join(line).rstrip() for line in (numbers, axis, marks)]


def draw_groups(found: Analysis, apart: float | None) -> list[str]:
    last = len(found.techniques)
    lines = []
    for group in found.groups(apart):
        start, end = (
            place(found.mean_ranks[who], last) for who in (group[0], group[-1])
        )
        lines.append("  " + " " * start + "=" * (end - start + 1))
    return lines or ["  no line, because every pair differs"]


def boxes_report(
    experiment: Experiment, instance: str | None, style: Style
) -> list[str]:
    """The distribution of the runs of one instance, or of the medians of all of them, as text."""
    if instance is None:
        values = {who: experiment.gaps(who) for who in experiment.techniques}
        title = f"The gaps of the {len(experiment.instances)} medians of each technique"
    else:
        one = next((one for one in experiment.instances if one.name == instance), None)
        if one is None:
            raise ValueError(f"there is no instance {instance}; see the command plan")
        values = {
            who: [
                100 * (cost / one.bound - 1) for cost in experiment.costs[one.name, who]
            ]
            for who in experiment.techniques
        }
        title = f"The gaps of the {experiment.plan.runs} runs of each technique on {instance}"
    logs = {
        who: [math.log10(max(gap, LEAST_GAP)) for gap in gaps]
        for who, gaps in values.items()
    }
    low, high, width = math.log10(LEAST_GAP), 3.5, 60
    rows = [
        f"  {who:<10} {box(five_numbers(logs[who]), low, high, width)}  {median(values[who]):>8,.2f}%"
        for who in experiment.techniques
    ]
    ends = [" "] * (width + 6)
    for power, name in ((-1, "0.1%"), (0, "1%"), (1, "10%"), (2, "100%"), (3, "1000%")):
        place = round((power - low) / (high - low) * (width - 1))
        ends[place : place + len(name)] = name
    return [
        style("bold", title),
        f"  {'':<10} {'':<{width}}  {'median':>9}",
        *rows,
        f"  {'':<10} {''.join(ends).rstrip()}",
        "",
        "  |--[==#==]--| is the least, the first quartile, the median, the third quartile and the most.",
        "  The axis is logarithmic. What is less than 0.1% is drawn at 0.1%.",
    ]


def curves_report(experiment: Experiment, instance: str, style: Style) -> list[str]:
    plan = experiment.plan
    if instance not in plan.curves:
        raise ValueError(
            f"the curves are of {' and '.join(plan.curves)}, not of {instance}"
        )
    bound = next(one.bound for one in experiment.instances if one.name == instance)
    parts = (
        [1, 2, 4, 8, 12, 16, 20] if plan.parts == 20 else list(range(1, plan.parts + 1))
    )
    rows = []
    for who in plan.techniques:
        cells = [who]
        for part in parts:
            _, low, middle, high, _ = band(experiment, instance, who, part - 1)
            if middle == math.inf:
                cells.append("no tour")
            else:
                gaps = [100 * (cost / bound - 1) for cost in (low, middle, high)]
                cells.append(f"{gaps[1]:,.1f} ({(gaps[2] - gaps[0]) / 2:,.1f})")
        rows.append(cells)
    header = ["technique", *(f"{100 * part / plan.parts:g}%" for part in parts)]
    return [
        style("bold", f"The best tour after each part of the budget on {instance}"),
        *table(header, rows, style),
        "",
        f"  The median of the {plan.runs} runs, in per cent above the lower bound, and in parentheses half of the",
        "  distance between the quartiles.",
    ]


def band(
    experiment: Experiment, instance: str, who: str, part: int
) -> tuple[float, float, float, float, float]:
    """The least, the quartiles and the most of the runs after some parts. A run without a tour is infinitely long."""
    runs = experiment.curves[instance, who]
    costs = [math.inf if run[part] is None else float(run[part] or 0) for run in runs]
    if math.inf in costs:
        ordered = sorted(costs)
        last = len(ordered) - 1
        return tuple(ordered[round(last * q / 4)] for q in range(5))  # type: ignore[return-value]
    return five_numbers(costs)


def choices_report(experiment: Experiment, style: Style) -> list[str]:
    """What the conclusions would be with one choice of the plan changed."""
    base = analyse(experiment)
    plan = experiment.plan
    others = [
        (
            f"the plan: {plan.summary}, {plan.zeros}, {len(plan.instances)} instances",
            base,
        ),
        ("the mean of the runs", analyse(experiment, summary="mean")),
        ("the best of the runs", analyse(experiment, summary="best")),
        ("the worst of the runs", analyse(experiment, summary="worst")),
        ("zeros dropped, by Wilcoxon's rule", analyse(experiment, zeros="drop")),
        *(
            (
                f"only {kind}, {len(experiment.of_kind(kind))} instances",
                analyse(experiment, experiment.of_kind(kind)),
            )
            for kind in sorted({one.kind for one in experiment.instances})
        ),
    ]
    verdicts = {(p.better, p.worse): p for p in base.pairs}
    rows, notes = [], []
    for name, found in others:
        changed, turned = [], 0
        for pair in verdicts.values():
            again = found.pair(pair.better, pair.worse)
            if again.different != pair.different:
                changed.append(f"{pair.better}-{pair.worse}")
            turned += again.different and pair.different and again.better != pair.better
        different = sum(pair.different for pair in found.pairs)
        rows.append([name, str(different), str(len(changed)), str(turned)])
        if changed:
            notes.append(f"  {name}: {', '.join(changed)}")
    return [
        style("bold", "The same analysis with one choice changed"),
        *table(
            ["choice", "pairs that differ", "verdicts changed", "turned around"],
            rows,
            style,
        ),
        *(["", "  The verdicts that changed:", *notes] if notes else []),
        "",
        "  Only the first line is the plan. The others say how much hangs on its choices.",
    ]


def pitfall_report(
    instances: int,
    runs: Sequence[int],
    spread: float,
    repeats: int,
    seed: int,
    style: Style,
) -> list[str]:
    level = Fraction(1, 20)
    _, true = pitfall.limit(instances, level)
    found = pitfall.simulate(instances, runs, spread, repeats, level, seed)
    rows = [
        [
            str(one.runs),
            str(instances),
            f"{100 * one.per_instance:.1f}%",
            str(instances * one.runs),
            f"{100 * one.per_run:.1f}%",
        ]
        for one in found
    ]
    names = [
        "runs",
        "pairs: medians",
        "false alarms",
        "pairs: every run",
        "false alarms",
    ]
    return [
        style(
            "bold",
            f"Two techniques that are equally good, on {instances} instances, {repeats:,} times",
        ),
        *table(names, rows, style, 0),
        "",
        "  None is better over all the instances. A test at the level of 5% may say that they differ in 5% of the",
        (
            f"  experiments; with {instances} pairs the exact one does in {100 * float(true):.2f}%."
        ),
        *(
            [
                "  Here each one is better on some instances. Taking every run for a pair breaks the promise, and more",
                f"  runs make it worse: they say more and more about the same {instances} instances, and nothing about others.",
            ]
            if spread
            else [
                "  With a spread of 0 no instance favours anybody, and a run is as good as an instance. That is what",
                "  taking every run for a pair assumes.",
            ]
        ),
    ]
