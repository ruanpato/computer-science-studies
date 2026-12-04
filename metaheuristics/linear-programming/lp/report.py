"""The reports of the terminal, as lines of text."""

import random
import time
from collections.abc import Sequence
from fractions import Fraction

from lp import branch, certificate, sensitivity
from lp.model import ZERO, Constraint, Model, Variable, total
from lp.simplex import Result, Step, solve
from lp.text import Style, expression, several, table, with_decimals
from lp.tour import Tour


def describe_bounds(one: Variable) -> str:
    if one.lower is None and one.upper is None:
        return f"{one.name} free"
    if one.lower is None:
        return f"{one.name} <= {one.upper}"
    if one.upper is None:
        return f"{one.name} >= {one.lower}"
    return f"{one.lower} <= {one.name} <= {one.upper}"


def model_report(model: Model, style: Style) -> list[str]:
    verb = "maximise" if model.maximise else "minimise"
    lines = [
        style(
            "bold", f"{model.name}: {verb} {model.goal} = {expression(model.objective)}"
        )
    ]
    width = max([len(row.name) for row in model.constraints], default=0)
    for row in model.constraints:
        lines.append(
            f"  {row.name + ':':{width + 1}} {expression(row.terms)} {row.relation} {row.right}"
        )
    lines.append("  " + ", ".join(describe_bounds(one) for one in model.variables))
    whole = [one.name for one in model.variables if one.integer]
    if whole:
        lines.append(f"  whole: {', '.join(whole)}")
    return lines


def tableau_report(
    step: Step, result: Result, number: int, rule: str, style: Style
) -> list[str]:
    """One tableau with the decision taken on it. In the second phase the artificial columns are gone."""
    form, tableau = result.standard, step.tableau
    shown = [
        j
        for j, c in enumerate(form.columns)
        if step.phase == 1 or c.kind != "artificial"
    ]
    name = "w" if step.phase == 1 else "z"
    lines = [style("bold", f"Phase {step.phase}, tableau {number}")]
    ratios = step.kind == "pivot"
    header = ["basis", *(form.columns[j].name for j in shown), "right"]
    rows = []
    for i, basic in enumerate(tableau.basis):
        cells = [
            f"[{tableau.rows[i][j]}]"
            if (i, j) == (step.leaving, step.entering)
            else str(tableau.rows[i][j])
            for j in shown
        ]
        rows.append([form.columns[basic].name, *cells, str(tableau.right[i])])
        if ratios:
            ratio = step.ratios[i]
            rows[-1].append("-" if ratio is None else str(ratio))
    rows.append([name, *(str(tableau.z[j]) for j in shown), str(tableau.value)])
    if ratios:
        header.append("ratio")
        rows[-1].append("")
    lines += table(header, rows, style)
    entering = "" if step.entering is None else form.columns[step.entering].name
    leaving = (
        "" if step.leaving is None else form.columns[tableau.basis[step.leaving]].name
    )
    if step.kind == "pivot":
        assert step.entering is not None and step.leaving is not None
        why = (
            f"the first column with a negative entry in {name}"
            if rule == "bland"
            else f"the most negative entry in {name}"
        )
        least = step.ratios[step.leaving]
        tied = sum(ratio == least for ratio in step.ratios) > 1
        lines.append(
            f"  {entering} enters: {why}. {leaving} leaves: {least} is the least ratio"
            + (", and it comes first among the ties." if tied else ".")
        )
    else:
        lines.append(
            {
                "feasible": "  w = 0: every artificial variable is 0, and the basis is feasible.",
                "infeasible": f"  No entry of w is negative and w = {tableau.value}: "
                "an artificial variable stays above 0.",
                "remove": f"  {leaving} is 0 and leaves the basis for {entering}.",
                "optimal": "  No entry of z is negative: the basis is optimal.",
                "unbounded": f"  {entering} enters and no entry of its column is positive: nothing stops it.",
                "cycle": "  This basis was here before.",
            }[step.kind]
        )
    return lines


def steps_report(model: Model, rule: str, style: Style) -> list[str]:
    steps: list[Step] = []
    result = solve(model, rule, steps.append)
    lines = form_report(result, style)
    for number, step in enumerate(steps, start=1):
        lines += ["", *tableau_report(step, result, number, rule, style)]
    return lines


def form_report(result: Result, style: Style) -> list[str]:
    """How the variables and the rows of the tableau come from the program."""
    form = result.standard
    lines = [style("bold", "The columns of the tableau")]
    moved = []
    for name in form.model.names:
        mine = [c for c in form.columns if c.variable == name]
        if len(mine) == 2:
            moved.append(f"{name} = {mine[0].name} - {mine[1].name}")
        elif mine[0].name != name:
            sign = "-" if mine[0].sign < 0 else "+"
            moved.append(f"{name} = {form.offsets[name]} {sign} {mine[0].name}")
    if moved:
        lines.append("  moved, so that nothing is below 0: " + ", ".join(moved))
    named = [row.name for row in form.model.constraints]
    caps = [
        one.name
        for one in form.model.variables
        if one.lower is not None and one.upper is not None
    ]
    named += [f"the upper bound of {name}" for name in caps]
    extra = [
        (i, c)
        for c in form.columns
        if c.kind == "slack"
        for i in [int(c.name.strip("s'")) - 1]
    ]
    slack = [f"{c.name} of {named[i]}" for i, c in extra if c.sign > 0]
    surplus = [f"{c.name} of {named[i]}" for i, c in extra if c.sign < 0]
    artificial = [
        f"{c.name} of {named[int(c.name.strip(chr(39) + 'a')) - 1]}"
        for c in form.columns
        if c.kind == "artificial"
    ]
    for title, words in (
        ("slack, what is left of a <=", slack),
        ("surplus, what is above a >=", surplus),
        ("artificial, for a first basis", artificial),
    ):
        if words:
            lines.append(f"  {title}: {', '.join(words)}")
    turned = [named[i] for i, flip in enumerate(form.flips) if flip < 0]
    if turned:
        lines.append(f"  multiplied by -1: {', '.join(turned)}")
    if not form.model.maximise:
        lines.append(f"  z is -{form.model.goal}, because the method maximises")
    if form.constant:
        lines.append(
            f"  z is without the constant {form.constant}, of the moved variables"
        )
    return lines


def point_lines(model: Model, point: dict[str, Fraction], style: Style) -> list[str]:
    lines = table(
        ["variable", "value"],
        [[name, with_decimals(point[name])] for name in model.names],
        style,
        left=2,
    )
    if not model.constraints:
        return lines
    rows = []
    for row in model.constraints:
        used = total(row.terms, point)
        rows.append(
            [
                row.name,
                str(used),
                row.relation,
                str(row.right),
                str(abs(row.right - used)),
            ]
        )
    return [
        *lines,
        "",
        *table(["constraint", "left side", "", "right side", "apart"], rows, style),
    ]


def proof_line(model: Model, multipliers: Sequence[Fraction]) -> str:
    """The constraints added up with their multipliers, as a bound that holds for every feasible point."""
    parts = {row.name: y for row, y in zip(model.constraints, multipliers, strict=True)}
    most = certificate.bound(model, multipliers)
    assert most is not None
    word = "most" if model.maximise else "least"
    added = expression({name: model.sign * y for name, y in parts.items()})
    rest = [
        name
        for name in model.names
        if model.sign * model.objective.get(name, ZERO)
        != sum(
            (
                y * row.terms.get(name, ZERO)
                for row, y in zip(model.constraints, multipliers, strict=True)
            ),
            ZERO,
        )
    ]
    bounds = f" and the bounds of {', '.join(rest)}" if rest else ""
    return f"Proof: the constraints added up as {added}{bounds} say that {model.goal} is {model.sign * most} at {word}."


def linear_report(model: Model, rule: str, style: Style) -> list[str]:
    result = solve(model.relaxed(), rule)
    first, second = result.pivots
    work = f"{several(first, 'pivot')} in phase 1 and {second} in phase 2"
    if result.status == "cycling":
        return [
            style(
                "red",
                f"No answer: after {work}, the last {result.cycle} bases repeat for ever.",
            ),
            "The rule of Bland never does that: use --rule bland.",
        ]
    faults = certificate.check(model, result)
    if faults:
        return [style("red", f"WRONG: {'; '.join(faults)}.")]
    if result.status == "infeasible":
        added = {
            row.name: y
            for row, y in zip(model.constraints, result.multipliers, strict=True)
        }
        lines = [style("red", f"There is no feasible point, found with {work}.")]
        if certificate.empty(model):
            return [
                *lines,
                "Proof: a variable has its upper bound below its lower bound.",
            ]
        most = certificate.bound(model, result.multipliers, objective=False)
        return [
            *lines,
            f"Proof: the constraints added up as {expression(added)}, with the bounds, say that 0 <= {most}.",
        ]
    assert result.point is not None
    if result.status == "unbounded":
        assert result.ray is not None
        return [
            style("red", f"{model.goal} has no best value, found with {work}."),
            "Proof: start at this point,",
            *point_lines(model, result.point, style),
            "and go on for ever in this direction, which breaks nothing:",
            *table(
                ["variable", "step"],
                [[name, str(result.ray[name])] for name in model.names],
                style,
            ),
            f"Each step changes {model.goal} by {total(model.objective, result.ray)}.",
        ]
    assert result.value is not None
    return [
        style(
            "green",
            f"The best {model.goal} is {with_decimals(result.value)}, found with {work}.",
        ),
        *point_lines(model, result.point, style),
        proof_line(model, result.multipliers),
    ]


def solve_report(
    model: Model, rule: str, steps: bool, relax: bool, nodes: int, style: Style
) -> list[str]:
    lines = [*model_report(model, style), ""]
    if steps:
        lines += [*steps_report(model, rule, style), ""]
    if not model.integer or relax:
        return lines + linear_report(model, rule, style)
    if steps:
        lines += [
            style("bold", "Without whole numbers"),
            *linear_report(model, rule, style),
            "",
        ]
    return lines + whole_report(
        model, branch.branch_and_bound(model, nodes, rule), style
    )


def whole_report(model: Model, search: branch.Search, style: Style) -> list[str]:
    work = (
        f"{several(search.solved, 'relaxation')} and {several(search.pivots, 'pivot')}"
    )
    faults = branch.check(model, search)
    if faults:
        return [style("red", f"WRONG: {'; '.join(faults)}.")]
    if search.status == "limit":
        lines = [
            style(
                "red",
                f"Stopped at the limit of nodes, after {work}, with parts of the tree open.",
            )
        ]
        if search.point is None:
            return [
                *lines,
                "No whole point was found, and nothing says that there is none. Try more with --nodes.",
            ]
        assert search.value is not None
        return [
            *lines,
            f"The best {model.goal} so far is {with_decimals(search.value)}, "
            + (
                "and no bound is known:"
                if search.bound is None
                else f"and {with_decimals(search.bound)} is a bound:"
            ),
            *point_lines(model, search.point, style),
        ]
    if search.status == "infeasible":
        return [
            style("red", f"There is no whole feasible point, found with {work}."),
            "Proof: the boxes of the tree cover every whole point, and each one has a proof that it is empty.",
        ]
    assert search.point is not None and search.value is not None
    if search.status == "unbounded":
        assert search.ray is not None
        return [
            style("red", f"{model.goal} has no best value, found with {work}."),
            "Proof: start at this whole point,",
            *point_lines(model, search.point, style),
            "and go on for ever with these whole steps, which break nothing:",
            *table(
                ["variable", "step"],
                [[n, str(search.ray[n])] for n in model.names],
                style,
            ),
            f"Each step changes {model.goal} by {total(model.objective, search.ray)}.",
        ]
    closed = sum(1 for node in search.nodes if not node.children)
    return [
        style(
            "green",
            f"The best {model.goal} is {with_decimals(search.value)}, found with {work}.",
        ),
        *point_lines(model, search.point, style),
        (
            f"Proof: the {several(closed, 'box', 'boxes')} of the tree cover every whole point, "
            "and each one has a proof that nothing in it is better."
        ),
    ]


STATES = {
    "branched": "divide {branch}",
    "whole": "whole",
    "worse": "cannot beat the best",
    "infeasible": "empty",
    "open": "still open",
}


def tree_report(model: Model, nodes: int, most: int, style: Style) -> list[str]:
    """The tree of branch and bound, with the order in which the relaxations were solved."""
    search = branch.branch_and_bound(model, nodes)
    lines: list[str] = []
    best = search.best_at if search.status == "optimal" else None

    def draw(number: int, before: str, joint: str) -> None:
        node = search.nodes[number]
        state = STATES[node.state].format(branch=node.branch)
        order = f"#{node.solved} " if node.solved else ""
        if node.state == "open" or not node.solved:
            words = "not solved" if node.state == "worse" else "open"
            text = f"{words}: {model.goal} {'<=' if model.maximise else '>='} {model.sign * (node.bound or ZERO)} from above"
        elif node.point is None:
            text = state
        else:
            where = ", ".join(
                f"{n} = {node.point[n]}" for n in model.names if node.point[n]
            )
            text = f"{model.goal} = {model.sign * (node.bound or ZERO)} at {where or 'zero'}: {state}"
        if number == best:
            text = style("green", text + ", the best")
        lines.append(
            f"{before}{joint}{order}{node.rule + ': ' if node.rule else ''}{text}"
        )
        deeper = before + ("" if not joint else "|  " if joint == "+- " else "   ")
        for i, child in enumerate(node.children):
            draw(child, deeper, "+- " if i + 1 < len(node.children) else "`- ")

    if search.status == "unbounded":
        lines = [
            "The relaxation has no best value, so there is no tree of bounds to draw."
        ]
    else:
        draw(0, "", "")
        if len(lines) > most:
            lines = [
                *lines[:most],
                f"... and {len(lines) - most} lines more; see --lines.",
            ]
    return [
        *model_report(model, style),
        "",
        *lines,
        "",
        *whole_report(model, search, style),
    ]


def edge(value: Fraction | None, side: str) -> str:
    return side if value is None else str(value)


def sensitivity_report(model: Model, style: Style) -> list[str]:
    result = solve(model.relaxed())
    if result.status != "optimal":
        return [*model_report(model, style), "", *linear_report(model, "bland", style)]
    lines = [*model_report(model, style), ""]
    if model.integer:
        lines += [
            "This is about the program without whole numbers, which is the one that has prices.",
            "",
        ]
    assert result.value is not None
    lines += [f"The best {model.goal} is {with_decimals(result.value)}.", ""]
    rows = [
        [
            one.name,
            str(one.used),
            str(one.right),
            str(one.price),
            edge(one.range.low, "any"),
            edge(one.range.high, "any"),
        ]
        for one in sensitivity.resources(result)
    ]
    if rows:
        lines += table(
            ["constraint", "left side", "right side", "price", "from", "to"],
            rows,
            style,
        )
        lines += [
            f"One unit more on the right side changes {model.goal} by the price, while the right side stays between",
            "'from' and 'to' and the rest does not change.",
            "",
        ]
    rows = [
        [
            one.name,
            str(one.value),
            str(one.factor),
            edge(one.range.low, "any"),
            edge(one.range.high, "any"),
        ]
        for one in sensitivity.activities(result)
    ]
    lines += table(["variable", "value", "factor", "from", "to"], rows, style)
    lines.append(
        f"The point stays the best while its factor in {model.goal} is between 'from' and 'to'."
    )
    last = result.tableau
    if any(value == 0 for value in last.right):
        lines.append(
            "A basic variable is 0, so other bases have the same point, and their ranges can be wider."
        )
    return lines


def compare_report(
    models: Sequence[Model], nodes: int, style: Style
) -> tuple[list[str], bool]:
    """Each program here and in HiGHS. The second value says whether they agree."""
    from lp import highs

    rows, good = [], True
    for model in models:
        for whole in (False, True) if model.integer else (False,):
            if whole:
                search = branch.branch_and_bound(model, nodes)
                status, value, point = search.status, search.value, search.point
            else:
                result = solve(model.relaxed())
                status, value, point = result.status, result.value, result.point
            other = highs.solve(model if whole else model.relaxed(), whole)
            if status == other.status == "optimal":
                assert (
                    value is not None and point is not None and other.point is not None
                )
                same = abs(float(value) - other.value) <= 1e-6 * (1 + abs(other.value))
                near = all(
                    abs(float(point[n]) - other.point[n]) < 1e-6 for n in model.names
                )
                words = "same point" if near else "another point, as good"
            else:
                same = (
                    status == other.status
                    or "limit" in (status, other.status)
                    or other.status == "unknown"
                )
                words = "" if status == other.status else "one of them gave up"
            good &= same
            rows.append(
                [
                    model.name,
                    "whole" if whole else "linear",
                    str(value) if status == "optimal" else status,
                    f"{other.value:.6f}" if other.status == "optimal" else other.status,
                    words if same else "DIFFERENT",
                ]
            )
    return table(["program", "kind", "here", "HiGHS", ""], rows, style, left=2), good


def random_program(size: int, rng: random.Random) -> Model:
    """As many constraints as variables, all <=, with whole numbers from 1 to 99 and room for the origin."""
    names = [f"x{j + 1}" for j in range(size)]
    return Model(
        f"random-{size}",
        True,
        {n: Fraction(rng.randint(1, 99)) for n in names},
        [Variable(n) for n in names],
        [
            Constraint(
                f"row{i + 1}",
                {n: Fraction(rng.randint(1, 99)) for n in names},
                "<=",
                Fraction(rng.randint(1000, 9999)),
            )
            for i in range(size)
        ],
    )


def digits(result: Result) -> int:
    """The longest numerator or denominator in the last tableau."""
    last = result.tableau
    numbers = [*last.right, *last.z, *(value for row in last.rows for value in row)]
    return max(len(str(max(abs(n.numerator), n.denominator))) for n in numbers)


def cost_report(sizes: Sequence[int], seed: int, style: Style) -> list[str]:
    """What the fractions cost: the only report with times, so it changes from run to run."""
    from lp import highs

    rows = []
    for size in sizes:
        model = random_program(size, random.Random(f"{seed} {size}"))
        cells = [str(size)]
        for rule in ("bland", "largest"):
            start = time.perf_counter()
            result = solve(model, rule)
            spent = time.perf_counter() - start
            cells += [str(sum(result.pivots)), f"{1000 * spent:,.0f} ms"]
        start = time.perf_counter()
        other = highs.solve(model, False)
        spent = time.perf_counter() - start
        assert result.value is not None
        apart = abs(float(result.value) - other.value) / other.value
        cells += [str(digits(result)), f"{1000 * spent:,.0f} ms", f"{apart:.0e}"]
        rows.append(cells)
    return [
        *table(
            [
                "size",
                "pivots, Bland",
                "time",
                "pivots, largest",
                "time",
                "digits",
                "HiGHS",
                "apart",
            ],
            rows,
            style,
        ),
        "digits is the longest numerator or denominator in the last tableau, and apart the relative difference of the",
        "two values. The times are of this run.",
    ]


def tour_report(tour: Tour, style: Style) -> list[str]:
    possible = 2 ** (tour.cities - 1) - tour.cities - 1
    rows = [
        [
            str(i),
            str(one.sets),
            with_decimals(one.length),
            str(one.broken),
            str(one.pivots),
        ]
        for i, one in enumerate(tour.rounds, start=1)
    ]
    return [
        f"{tour.cities} cities, {several(tour.cities * (tour.cities - 1) // 2, 'road')}, two roads at each city.",
        *table(["program", "sets", "length", "broken sets", "pivots"], rows, style),
        f"The last one breaks none of the {possible:,} sets, with a constraint for {tour.rounds[-1].sets} of them.",
        f"Whole roads: {several(tour.search.solved, 'relaxation')}.",
        style(
            "green",
            f"The shortest tour has length {tour.length}: {' '.join(map(str, tour.order))}.",
        ),
    ]
