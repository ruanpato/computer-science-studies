"""A scripted session: each scene shows a command, says what to look at and checks it."""

from collections.abc import Callable, Sequence
from fractions import Fraction
from typing import TextIO

from comparison import pitfall, report
from comparison.analysis import analyse
from comparison.experiment import Experiment, load
from comparison.text import Style
from comparison.wilcoxon import exact_p, signed_ranks

BY_HAND = [Fraction(value) for value in (-4, -1, 3, -6, -2, -5)]

Scene = tuple[str, str, Callable[[], Sequence[str]], Callable[[], tuple[bool, str]]]


def scenes(experiment: Experiment, style: Style) -> list[Scene]:
    found = analyse(experiment)
    names = [one.name for one in experiment.instances]

    def counted() -> tuple[bool, str]:
        runs = sum(len(costs) for costs in experiment.costs.values())
        return runs == 2880, f"runs.csv has {runs:,} runs, each one of the plan once"

    def by_hand() -> tuple[bool, str]:
        p = exact_p(signed_ranks(BY_HAND))
        return p == Fraction(10, 64), f"10 of the 64 ways are as far apart, {p}"

    def first() -> tuple[bool, str]:
        whole = found.friedman
        return (
            whole.p < 1e-20 and found.techniques[0] == "memetic",
            f"the mean ranks agree with a W of {whole.agreement:.2f}, and the memetic algorithm is first",
        )

    def every_pair() -> tuple[bool, str]:
        weak = [pair for pair in found.pairs if pair.adjusted > Fraction(1, 100)]
        words = ", ".join(f"{pair.better}-{pair.worse}" for pair in weak)
        return (
            len(weak) == 3 and all(pair.different for pair in found.pairs),
            f"all the pairs differ at 5%, and three of them not at 1%: {words}",
        )

    def one_pair() -> tuple[bool, str]:
        wins = found.pair("annealing", "local").wins
        return wins == (
            17,
            2,
            5,
        ), f"annealing is shorter on {wins[0]} instances and longer on {wins[2]}"

    def groups() -> tuple[bool, str]:
        return found.groups() == [], "the planned test joins no techniques"

    def slow_start() -> tuple[bool, str]:
        name = names[names.index("uniform-200-121")]
        early = report.band(experiment, name, "annealing", 3)[2]
        local = report.band(experiment, name, "local", 3)[2]
        late = report.band(experiment, name, "annealing", 19)[2]
        local_late = report.band(experiment, name, "local", 19)[2]
        return (
            early > local and late < local_late,
            "after a fifth of the budget annealing is behind the local search, and at the end ahead",
        )

    def fragile() -> tuple[bool, str]:
        again = analyse(experiment, summary="mean")
        changed = [p for p in again.pairs if not p.different]
        return (
            {frozenset((p.better, p.worse)) for p in changed}
            == {frozenset(("annealing", "local")), frozenset(("tabu", "ants"))},
            "with the mean in the place of the median, two of the three weak pairs are not shown to differ",
        )

    def alarms() -> tuple[bool, str]:
        level = Fraction(1, 20)
        (one,) = pitfall.simulate(24, [15], 1.0, 2000, level, 2026)
        return (
            one.per_instance < 0.1 and one.per_run > 0.3,
            (
                f"{100 * one.per_run:.0f}% false alarms with every run as a pair, "
                f"{100 * one.per_instance:.0f}% with the medians"
            ),
        )

    return [
        (
            "The plan",
            "What was fixed before the first run.",
            lambda: report.plan_report(experiment, style),
            counted,
        ),
        (
            "A test small enough to check by hand",
            "Six differences, five of them negative.",
            lambda: report.signs_report(BY_HAND, "pratt", style),
            by_hand,
        ),
        (
            "All the techniques at once",
            "The ranks on each instance, and Friedman's test.",
            lambda: report.ranks_report(experiment, style),
            first,
        ),
        (
            "Which ones differ",
            "28 pairs, with the p-values corrected for being 28.",
            lambda: report.pairs_report(experiment, style),
            every_pair,
        ),
        (
            "A close pair, instance by instance",
            "Annealing and the local search, with the ranks that the test adds up.",
            lambda: report.pair_report(experiment, "annealing", "local", style),
            one_pair,
        ),
        (
            "The ranks on a line",
            "Two tests that do not say the same.",
            lambda: report.diagram_report(experiment, style),
            groups,
        ),
        (
            "How the costs are spread",
            "The medians of the 24 instances, as box plots.",
            lambda: report.boxes_report(experiment, None, style),
            lambda: (
                min(experiment.gaps("random")) > 100,
                "random search is never within 100% of the bound",
            ),
        ),
        (
            "The whole run",
            "The best tour after each part of the budget.",
            lambda: report.curves_report(experiment, "uniform-200-121", style),
            slow_start,
        ),
        (
            "What hangs on the choices",
            "The same analysis with one thing changed at a time.",
            lambda: report.choices_report(experiment, style),
            fragile,
        ),
        (
            "The usual mistake",
            "Two equal techniques, and runs that are taken for pairs.",
            lambda: report.pitfall_report(24, [1, 15], 1.0, 2000, 2026, style),
            alarms,
        ),
    ]


def play(out: TextIO, style: Style) -> int:
    failed = 0
    played = scenes(load(), style)
    for number, (title, what, show, check) in enumerate(played, start=1):
        print(style("bold", f"== Scene {number}: {title}"), file=out)
        print(f"{what}\n", file=out)
        print("\n".join(show()), file=out)
        right, words = check()
        failed += not right
        mark = style("green", "checked:") if right else style("red", "WRONG:")
        print(f"\n{mark} {words}.\n", file=out)
    if failed:
        print(
            f"{failed} of the {len(played)} scenes did not show what they say.",
            file=out,
        )
        return 1
    print(f"All {len(played)} scenes passed.", file=out)
    return 0
