"""A scripted session: each scene shows a command, says what to look at and checks it."""

from collections.abc import Callable, Sequence
from fractions import Fraction
from pathlib import Path
from typing import TextIO

from lp import branch, report, sensitivity
from lp.cli import find
from lp.simplex import Step, solve
from lp.text import Style
from lp.tour import read_cities, solve_tour

CAFES = (
    Path(__file__).resolve().parents[2]
    / "travelling-salesman"
    / "examples"
    / "cafes.tsp"
)

Scene = tuple[str, str, Callable[[], Sequence[str]], Callable[[], tuple[bool, str]]]


def scenes(style: Style) -> list[Scene]:
    workshop, circus, beale = find("workshop"), find("circus"), find("beale")
    castle, kettle, socks, picnic = (
        find(n) for n in ("castle", "kettle", "socks", "picnic")
    )
    tour = solve_tour(read_cities(CAFES))

    def by_tableaux() -> tuple[bool, str]:
        steps: list[Step] = []
        result = solve(workshop, watch=steps.append)
        return (
            result.value == Fraction(375, 4) and len(steps) == 5,
            f"{len(steps)} tableaux, and the last one says {result.value}",
        )

    def whole() -> tuple[bool, str]:
        search = branch.branch_and_bound(workshop)
        return (
            search.value == 90 and search.point == {"umbrellas": 10, "hats": 0},
            "the best whole plan makes no hats at all, and 9 umbrellas and 1 hat, the plan rounded down, earn 88",
        )

    def shared_out() -> tuple[bool, str]:
        rounded = {
            "llamas": Fraction(5),
            "ducks": Fraction(4),
            "bear": Fraction(2),
            "snails": Fraction(3),
        }
        broken = circus.broken(rounded)
        search = branch.branch_and_bound(circus)
        return (
            broken == ["glitter does not hold"] and search.value == 3975,
            "the nearest whole plan needs more glitter than there is, and the best one earns 3975",
        )

    def prices() -> tuple[bool, str]:
        price = {
            one.name: one.price
            for one in sensitivity.resources(solve(circus.relaxed()))
        }
        return (
            price["tent"] == 0 and price["quiet"] < 0,
            f"an hour more of tent is worth nothing, and one more quiet show costs {-price['quiet']} coins",
        )

    def circles() -> tuple[bool, str]:
        stuck, done = solve(beale, "largest"), solve(beale)
        return (
            stuck.status == "cycling"
            and stuck.cycle == 6
            and done.value == Fraction(5, 4),
            "the largest coefficient comes back to its first basis after 6 pivots, and Bland's rule finds 5/4",
        )

    def two_kinds() -> tuple[bool, str]:
        return (
            solve(castle).status == "infeasible" and solve(picnic).value == 21,
            "an answer without a point has a proof too, as the sum of three lines that contradict each other",
        )

    def endless() -> tuple[bool, str]:
        search = branch.branch_and_bound(kettle)
        return (
            search.status == "unbounded",
            "the answer is a direction of whole steps, and the search stops there",
        )

    def odd() -> tuple[bool, str]:
        search = branch.branch_and_bound(socks, 40)
        return (
            search.status == "limit",
            "the search says that it does not know, and does not run for ever",
        )

    def agree() -> tuple[bool, str]:
        _, good = report.compare_report(
            [workshop, circus, picnic, castle, kettle], 200, style
        )
        return good, "HiGHS gives the same values in floating point"

    def shortest() -> tuple[bool, str]:
        return (
            tour.length == 3482 and not tour.rounds[-1].broken,
            f"{tour.rounds[-1].sets} constraints for sets are enough, and the tour of {tour.length} is the shortest",
        )

    return [
        (
            "Tableau by tableau",
            "A workshop with two products: the first phase finds a plan, the second one improves it.",
            lambda: report.solve_report(workshop, "bland", True, True, 1, style),
            by_tableaux,
        ),
        (
            "Half a hat is no hat",
            "The same workshop in whole numbers, as a tree.",
            lambda: report.tree_report(workshop, 100, 60, style),
            whole,
        ),
        (
            "The circus shares out its week",
            "Four acts, three things that run out, and two promises.",
            lambda: report.tree_report(circus, 100, 60, style),
            shared_out,
        ),
        (
            "What an hour of the tent is worth",
            "The prices and the ranges, read in the last tableau.",
            lambda: report.sensitivity_report(circus, style),
            prices,
        ),
        (
            "Round in circles",
            "The example of Beale with the rule of the largest coefficient.",
            lambda: report.solve_report(beale, "largest", False, False, 1, style),
            circles,
        ),
        (
            "A castle that cannot be built",
            "Three lines that do not go together.",
            lambda: report.solve_report(castle, "bland", False, False, 1, style),
            two_kinds,
        ),
        (
            "A kettle without end",
            "Whole numbers, and no best one.",
            lambda: report.solve_report(kettle, "bland", False, False, 100, style),
            endless,
        ),
        (
            "One sock too many",
            "Twice a number minus twice another one is never 1, and each half of the box is like the whole.",
            lambda: report.solve_report(socks, "bland", False, False, 40, style),
            odd,
        ),
        (
            "A second opinion",
            "The same programs in HiGHS, through SciPy.",
            lambda: report.compare_report(
                [workshop, circus, picnic, castle, kettle], 200, style
            )[0],
            agree,
        ),
        (
            "Thirteen cafes",
            "The shortest tour of a map of travelling-salesman, as an integer program.",
            lambda: report.tour_report(tour, style),
            shortest,
        ),
    ]


def play(out: TextIO, style: Style) -> int:
    failed = 0
    played = scenes(style)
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
