"""What each command prints, as lines."""

import math
from pathlib import Path

from algorithm_analysis import amortized, growth, measurements, predictions
from algorithm_analysis.errors import AnalysisError
from algorithm_analysis.formatting import Style, percent, table
from algorithm_analysis.master import Recurrence, master


def comparison_report(path: Path, style: Style) -> tuple[list[str], bool]:
    measured = measurements.read(path)
    found = predictions.compare(measured)
    if not found:
        raise AnalysisError(f"{path} has none of the sorts that have a prediction.")
    rows = [
        [
            one.prediction.name,
            one.prediction.formula,
            "exact" if one.prediction.exact else "average",
            f"{one.series.sizes[-1]:,}",
            f"{one.series.values[-1]:,.0f}",
            f"{one.predicted[-1]:,.0f}",
            percent(one.worst),
            "ok" if one.agrees else "FAILED",
        ]
        for one in found
    ]
    header = ["sort and input", "comparisons", "kind"]
    header += ["items", "measured", "predicted", "worst", ""]
    lines = table(header, rows, style, words=3)
    lines.append("")
    lines.append(
        'Measured and predicted are at the largest size, and "worst" is the largest difference at any size.'
    )
    quick = measured.get("quick random")
    if quick:
        distances = predictions.quick_distances(quick)
        low, high = min(distances), max(distances)
        lines.append(
            f"The quick sort on random items is from {low:.2f} to {high:+.2f} standard deviations of its average."
        )
    return lines, all(one.agrees for one in found)


def fit_report(path: Path, metric: str, style: Style) -> list[str]:
    rows = []
    for name, series in measurements.read(path, metric).items():
        best, second = growth.fits(series.points)[:2]
        rows.append(
            [
                name,
                best.growth,
                f"{best.constant:.4g}",
                percent(best.spread),
                second.growth,
                percent(second.spread),
            ]
        )
    unit = "microseconds" if metric == "time" else "comparisons"
    header = ["sort and input", "best fit", "constant", "spread", "next", "spread"]
    return [
        f"The growth that fits the {unit} best, among {', '.join(growth.CANDIDATES)}:",
        "",
        *table(header, rows, style, words=2),
        "",
        "The spread is the typical distance between a point and the curve. Where the two spreads are close, the sizes",
        "do not tell the two growths apart.",
    ]


def master_report(recurrence: Recurrence, style: Style) -> list[str]:
    answer = master(recurrence)
    lines = [style.bold(str(recurrence)), f"{answer.reason}."]
    if answer.case:
        lines.append(
            f"Case {answer.case} of the master theorem: Theta({answer.growth})."
        )
    else:
        lines.append(
            f"The master theorem does not apply. The tree adds up to Theta({answer.growth})."
        )
    depth = 8
    n = recurrence.b**depth
    costs = recurrence.levels(depth)
    rows = [
        [
            str(level),
            f"{recurrence.a**level:,}",
            f"{recurrence.b ** (depth - level):,}",
            f"{cost:,.1f}",
            percent(cost / math.fsum(costs)),
        ]
        for level, cost in enumerate(costs)
    ]
    header = ["level", "calls", "size", "cost of the level", "of the total"]
    lines += ["", f"The recursion tree of n = {n:,}, with T(1) = 1:", ""]
    lines += table(header, rows, style, words=0)
    depths = (5, 10, 20, 40)
    ratios = [
        recurrence.solve(d) / answer.value(float(recurrence.b) ** d) for d in depths
    ]
    lines += ["", f"T(n) over {answer.growth}, which settles as n grows:", ""]
    lines += table(
        ["n", *(f"{recurrence.b}^{d}" for d in depths)],
        [["ratio", *(f"{ratio:.3f}" for ratio in ratios)]],
        style,
        words=1,
    )
    return lines


def array_report(count: int, grow: amortized.Growth, style: Style) -> list[str]:
    if count < 1:
        raise AnalysisError("The number of appends has to be 1 or more.")
    steps = amortized.appends(count, grow)
    shown = [
        step for step in steps if step.number <= 9 or step.cost > 1 or step == steps[-1]
    ]
    rows = [
        [
            f"{step.number:,}",
            f"{step.cost:,}",
            f"{step.capacity:,}",
            f"{step.total:,}",
            f"{step.total / step.number:.3f}",
            f"{step.credit:,}",
            f"{step.potential:,.0f}",
            f"{step.amortized:,.0f}",
        ]
        for step in shown
    ]
    header = ["append", "cost", "capacity", "total", "per append"]
    header += ["credit", "potential", "cost + change"]
    return [
        *table(header, rows, style, words=0),
        "",
        "Only the first nine appends, the ones that copy and the last one are shown.",
        f"Credit: each append pays {amortized.CHARGE} and spends its cost, so it has to stay above 0.",
        "Potential: 2 size - capacity from half full on, and capacity / 2 - size below that.",
    ]
