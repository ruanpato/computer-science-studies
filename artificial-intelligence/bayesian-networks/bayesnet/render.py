"""Networks, answers and errors as lines of ASCII text, and as Mermaid. The tables come from the work on Markov chains."""

import math
from collections.abc import Collection, Mapping, Sequence

import numpy as np

from bayesnet.exact import Answer, Step
from bayesnet.factors import Factor
from bayesnet.network import Evidence, Network
from bayesnet.report import LIMIT, Growth, Trial, Verdict
from markov.render import Style, number, table

BAR = 30
MARKS = {"rejection": "r", "weighting": "w", "gibbs": "g"}


def question(network: Network, query: str, evidence: Evidence) -> str:
    known = ", ".join(f"{n}={network[n].states[k]}" for n, k in evidence.items())
    return f"P({query} | {known})" if known else f"P({query})"


def describe(network: Network) -> str:
    arrows = sum(len(one.parents) for one in network.variables)
    return (
        f"{len(network.names)} variables, {arrows} arrows, {network.numbers()} numbers "
        f"instead of {network.worlds() - 1:,}"
    )


def structure(network: Network, style: Style) -> list[str]:
    """Each variable with its states, its parents and its Markov blanket."""
    rows = [
        (
            one.name,
            " ".join(one.states),
            " ".join(one.parents) or "-",
            " ".join(network.blanket(one.name)) or "-",
        )
        for one in network.variables
    ]
    header = ("variable", "states", "parents", "Markov blanket")
    widths = [max(len(row[k]) for row in (header, *rows)) for k in range(3)]
    lines = [
        "  ".join(f"{cell:<{w}}" for cell, w in zip(row, (*widths, 0), strict=True))
        for row in (header, *rows)
    ]
    return [style.bold(lines[0].rstrip()), *(line.rstrip() for line in lines[1:])]


def probability_table(network: Network, name: str, style: Style) -> list[str]:
    """The table of one variable, one row for each combination of states of its parents."""
    one = network[name]
    given = [network[parent].states for parent in one.parents]
    rows = [
        (
            " ".join(s[i] for s, i in zip(given, row, strict=True)) or "-",
            *(number(p) for p in one.table[row]),
        )
        for row in np.ndindex(one.table.shape[:-1])
    ]
    head = f"{name} | {' '.join(one.parents)}" if one.parents else name
    return table((head, *one.states), rows, style)


def mermaid(network: Network, observed: Collection[str] = ()) -> str:
    """The arrows as a Mermaid flowchart. The observed variables are in boxes with double sides."""
    lines = ["flowchart TD"]
    for one in network.variables:
        box = f"[[{one.name}]]" if one.name in observed else f"({one.name})"
        lines.append(f"    {one.name}{box}")
    for one in network.variables:
        lines += [f"    {parent} --> {one.name}" for parent in one.parents]
    return "\n".join(lines)


def distribution(
    states: Sequence[str], probabilities: np.ndarray, width: int = 0
) -> list[str]:
    """One line for each state, with its probability and a bar."""
    width = max(width, *map(len, states))
    return [
        f"{state:<{width}}  {p:.4f}  {'#' * round(float(p) * BAR)}".rstrip()
        for state, p in zip(states, probabilities, strict=True)
    ]


def belief_lines(
    network: Network, found: Mapping[str, np.ndarray], evidence: Evidence, style: Style
) -> list[str]:
    """Every variable with the probability of each state, and the observed ones marked."""
    width = max(len(state) for one in network.variables for state in one.states)
    name_width = max(map(len, network.names))
    lines = []
    for name in network.names:
        shown = distribution(network[name].states, found[name], width)
        for k, line in enumerate(shown):
            label = f"{name if k == 0 else '':<{name_width}}"
            if name in evidence:
                mark = " observed" if k == evidence[name] else ""
                lines.append(style.green(f"{label}  {line}{mark}"))
            else:
                lines.append(f"{style.bold(label)}  {line}".rstrip())
    return lines


def verdict_table(
    states: Sequence[str],
    answer: Answer,
    verdicts: Sequence[Verdict],
    style: Style,
) -> list[str]:
    """The exact probabilities and the ones of each sampler, and below them how much each run is worth."""
    header = ("state", "exact", *(v.estimate.method for v in verdicts))
    rows = [
        (
            state,
            f"{answer.probabilities[k]:.5f}",
            *(
                f"{v.estimate.probabilities[k]:.5f}" if v.estimate.answered else "none"
                for v in verdicts
            ),
        )
        for k, state in enumerate(states)
    ]
    lines = [*table(header, rows, style), ""]
    rows = [
        (
            v.estimate.method,
            f"{v.estimate.drawn:,}",
            f"{v.estimate.used:,}",
            f"{v.estimate.effective:,.0f}",
            number(v.errors[0]) if v.estimate.answered else "-",
            f"{v.distances[0]:.2f}" if v.estimate.answered else "-",
            f"{v.estimate.rhat:.4f}" if v.estimate.method == "gibbs" else "-",
        )
        for v in verdicts
    ]
    header = ("method", "drawn", "used", "effective", "std. error", "apart", "R-hat")
    lines += table(header, rows, style)
    for v in verdicts:
        lines += remarks(v, style)
    return lines


def remarks(v: Verdict, style: Style) -> list[str]:
    """What is wrong with a run, when something is."""
    one = v.estimate
    if not one.answered:
        text = {
            "rejection": "no world agreed with the evidence: draw more, or use another method",
            "weighting": "every world had weight 0: draw more, or use elimination",
        }[one.method]
    elif one.method == "gibbs" and not v.healthy:
        text = "its chains disagree or hardly move (R-hat below 1.01 and 400 effective draws are wanted)"
    elif not v.healthy:
        text = f"it has only {one.effective:,.0f} effective draws"
    elif not v.agrees:
        text = f"it is more than {LIMIT} standard errors from the exact answer"
    else:
        return []
    return [style.red(f"{one.method}: {text}.")]


def named(names: Sequence[str]) -> str:
    return f"f({', '.join(names)})" if names else "a number"


def step_lines(network: Network, step: Step, position: int, style: Style) -> list[str]:
    """One variable eliminated: what was multiplied, how big it was and the factor that came out."""
    joined = " * ".join(named(names) for names in step.joined)
    lines = [
        style.bold(f"{position}. Eliminate {step.name}"),
        f"   add over {step.name}: {joined}, {step.size} numbers",
    ]
    if step.factor.table.size > 12:
        size = step.factor.table.size
        return [*lines, f"   gives {named(step.factor.names)}, {size} numbers"]
    lines.append(f"   gives {named(step.factor.names)}")
    return lines + [f"      {line}" for line in factor_lines(network, step.factor)]


def factor_lines(network: Network, factor: Factor) -> list[str]:
    states = [network[name].states for name in factor.names]
    labels = [
        " ".join(s[i] for s, i in zip(states, cell, strict=True))
        for cell in np.ndindex(factor.table.shape)
    ]
    width = max(map(len, labels))
    return [
        f"{label:<{width}}  {value:.6g}".strip()
        for label, value in zip(labels, factor.values.ravel(), strict=True)
    ]


def growth_table(results: Sequence[Growth], runs: int, style: Style) -> list[str]:
    """The measured error of each sampler at each number of samples, with the one that theory expects."""
    header = ["samples"]
    for one in results:
        header += [one.method, "expected"]
    rows = []
    for k, count in enumerate(results[0].counts):
        row = [f"{count:,}"]
        for one in results:
            cell = f"{one.measured[k]:.4f}" if one.answers[k] else "-"
            row += [cell + "*" * (one.answers[k] < runs), f"{one.expected[k]:.4f}"]
        rows.append(row)
    lines = table(header, rows, style)
    if any(min(one.answers) < runs for one in results):
        lines.append("* only the runs where some world agreed with the evidence")
    return lines


def growth_chart(results: Sequence[Growth], style: Style, rows: int = 13) -> list[str]:
    """Error against samples, both in powers of ten: a line that falls by one half of a decade for each decade."""
    values = [v for one in results for v in one.measured if v > 0 and math.isfinite(v)]
    low, high = math.log10(min(values)), math.log10(max(values))
    counts = results[0].counts
    left, right = math.log10(counts[0]), math.log10(counts[-1])
    width = 61
    canvas = [[" "] * width for _ in range(rows)]
    for one in results:
        for count, value in zip(one.counts, one.measured, strict=True):
            if not (value > 0 and math.isfinite(value)):
                continue
            column = round((math.log10(count) - left) / (right - left) * (width - 1))
            row = round((high - math.log10(value)) / (high - low) * (rows - 1))
            taken = canvas[row][column] != " "
            canvas[row][column] = "*" if taken else MARKS[one.method]
    lines = []
    for k, cells in enumerate(canvas):
        value = 10 ** (high - k / (rows - 1) * (high - low))
        label = f"{value:>9.2g}" if k % 4 == 0 else " " * 9
        lines.append(f"{style.dim(label)} |{''.join(cells)}".rstrip())
    end = f"{counts[-1]:,}"
    lines.append(style.dim(f"{'samples':>9}  {counts[0]:<{width - len(end)},}{end}"))
    names = ", ".join(f"{mark} {name}" for name, mark in MARKS.items())
    lines.append(style.dim(f"{'':>11}error, {names}, * more than one"))
    return lines


def growth_mermaid(results: Sequence[Growth], title: str) -> str:
    """The same chart in Mermaid, with the logarithm of the error, because its axes are linear."""
    counts = ", ".join(f'"{count}"' for count in results[0].counts)
    lines = [
        "xychart-beta",
        f'    title "{title}"',
        f'    x-axis "samples" [{counts}]',
        '    y-axis "log10 of the error"',
    ]
    for one in results:
        logs = ", ".join(f"{math.log10(value):.2f}" for value in one.measured)
        lines.append(f"    line [{logs}]")
    return "\n".join(lines)


def order_table(trials: Sequence[Trial], style: Style, timed: bool) -> list[str]:
    header = ["order", "largest product", "multiplications"]
    rows = []
    for one in trials:
        done = one.multiplications is not None
        row = [one.how, f"{one.largest:,}"]
        row.append(f"{one.multiplications:,}" if done else "not run")
        if timed:
            row.append(f"{one.seconds * 1e3:.2f} ms" if done else "-")
        rows.append(row)
    return table(header + ["time"] * timed, rows, style)
