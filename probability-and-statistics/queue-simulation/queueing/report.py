"""What the commands print, as lines of ASCII text."""

import math
from collections.abc import Sequence

import numpy as np

from markov.render import Style, bars, number, table
from montecarlo.intervals import z_value
from montecarlo.report import xychart
from queueing import engine, mistakes, services, theory, transient, workload
from queueing.experiment import (
    Estimate,
    Queue,
    compare,
    draw,
    inside_at,
    queue_at,
)
from queueing.theory import NAMES, Measures

LOADS = (0.3, 0.5, 0.7, 0.8, 0.9)


def percent(share: float) -> str:
    return f"{100 * share:.2f}%"


def value(x: float) -> str:
    return number(x) if math.isfinite(x) else "-" if math.isnan(x) else "no limit"


def times(count: int, one: str) -> str:
    return f"{count:,} {one}{'' if count == 1 else 's'}"


def describe(queue: Queue) -> str:
    return (
        f"{queue.name}: {queue.arrival_rate:g} arrivals per minute, {times(queue.servers, 'server')} "
        f"at {queue.service_rate:g} per minute, load {queue.load:g}"
    )


def endless(queue: Queue) -> str:
    """What happens instead of a steady state."""
    extra = queue.arrival_rate - queue.servers * queue.service_rate
    if queue.load == 1:
        return "With a load of 1 the line has no average: it wanders, and gets longer like the square root of the time."
    return f"With a load above 1 the line gets longer by {extra:.4g} customers per minute, for ever."


# The formulas


def theory_report(
    arrival_rate: float, service_rate: float, servers: Sequence[int], style: Style
) -> list[str]:
    """The M/M/c formulas, with one column for each number of servers."""
    found = [theory.mmc(arrival_rate, service_rate, c) for c in servers]
    late = [
        theory.waits_longer(1 / service_rate, arrival_rate, service_rate, c)
        for c in servers
    ]
    rows = [("load", *(value(arrival_rate / service_rate / c) for c in servers))]
    rows += [
        (NAMES[name], *(value(getattr(one, name)) for one in found))
        for name in Measures._fields
    ]
    rows.append(("P(wait > a service)", *map(value, late)))
    header = ("", *(f"c = {c}" for c in servers))
    lines = [
        f"M/M/c with {arrival_rate:g} arrivals per minute, and {service_rate:g} per minute served by each server",
        "",
        *table(header, rows, style),
    ]
    if any(math.isinf(one.waiting) for one in found):
        lines += ["", "Where a value has no limit, the line grows for ever."]
    return lines


# One run


def number_chart(queue: Queue, result: engine.Result) -> list[str]:
    """The share of the time with each number inside, as bars, and the formula as marks. Where the line grows for ever the numbers
    are grouped, and there is no formula."""
    shares = np.array(result.simulation.time_with) / result.observed
    if queue.load >= 1:
        width = math.ceil(len(shares) / 16)
        starts = range(0, len(shares), width)
        names = [f"{n}-{n + width - 1}" if width > 1 else str(n) for n in starts]
        return bars(names, [shares[n : n + width].sum() for n in starts])
    shown = min(len(shares), 16)
    more = len(shares) > shown
    names = [*map(str, range(shown)), *([f"{shown}+"] if more else [])]
    seen = [*shares[:shown], *([shares[shown:].sum()] if more else [])]
    if queue.law != "exponential":
        return bars(names, seen)
    p = theory.states(queue.arrival_rate, queue.service_rate, queue.servers, shown)
    marks = [*p[:shown], *([1 - p[:shown].sum()] if more else [])]
    return bars(names, seen, marks)


def run_report(queue: Queue, customers: int, seed: int, style: Style) -> list[str]:
    """A day of work: the doors open with nobody inside, and close when the last customer leaves."""
    lines = [describe(queue)]
    if customers == 0:
        return [
            *lines,
            "Nobody came: there is no wait to average, and the clock did not move.",
        ]
    arrivals, work, _ = draw(queue, 0.0, customers, seed)
    came = arrivals[:customers].tolist()
    result = engine.simulate(queue.servers, came, work[:customers].tolist())
    clock = result.simulation.clock
    rate = customers / clock
    seen = Measures(
        engine.mean(result.waits),
        engine.mean(result.sojourns),
        result.queue_length,
        result.number_inside,
        result.utilisation,
        engine.mean([float(wait > 0) for wait in result.waits]),
    )
    known = queue.load >= 1 or queue.servers == 1 or queue.law == "exponential"
    exact = queue.theory if known else Measures(*[math.nan] * 6)
    rows = [
        (NAMES[name], value(getattr(seen, name)), value(getattr(exact, name)))
        for name in Measures._fields
    ]
    lines += [
        f"{times(customers, 'customer')} in {clock:.1f} minutes, from an empty room to an empty room, with seed {seed}",
        "",
        *table(("", "this run", "steady state"), rows, style),
        "",
        "Little's law: the clock counted the line, and the customers counted their waits",
        *table(
            ("", "by the clock", "rate x time"),
            [
                (
                    "in the line",
                    value(seen.queue_length),
                    value(rate * seen.waiting),
                ),
                (
                    "inside",
                    value(seen.number_inside),
                    value(rate * seen.sojourn),
                ),
            ],
            style,
        ),
        "",
        "Share of the time with each number of customers inside"
        + (
            " (| is the formula)"
            if queue.load < 1 and queue.law == "exponential"
            else ""
        ),
        *number_chart(queue, result),
        "",
    ]
    if queue.load >= 1:
        lines.append(endless(queue))
    else:
        lines.append(
            "One run has no interval around it, and it started empty: compare does it properly."
        )
    return lines


# Many runs


def verdicts(found: Sequence[Estimate], level: float, style: Style) -> list[str]:
    missed = sum(not one.holds(level) for one in found)
    wrong = [one for one in found if not one.agrees]
    lines = [
        f"{len(found) - missed} of the {len(found)} intervals hold the theory. Of right intervals at {level:.0%}, "
        + f"{len(found) * (1 - level):.1f} in {len(found)} miss on average."
    ]
    if wrong:
        names = ", ".join(NAMES[one.name] for one in wrong)
        lines.append(style.red(f"Too far for chance, one time in a million: {names}."))
    else:
        lines.append(
            style.green("None is farther than chance takes it one time in a million.")
        )
    return lines


def estimate_rows(
    label: str, found: Sequence[Estimate], level: float
) -> list[tuple[str, ...]]:
    return [
        (
            label if k == 0 else "",
            NAMES[one.name],
            value(one.exact),
            value(one.simulated),
            number(one.half(level)) + (" " if one.holds(level) else "!"),
        )
        for k, one in enumerate(found)
    ]


def setting(runs: int, customers: int, level: float, seed: int) -> list[str]:
    return [
        f"{runs} independent runs, each with {customers:,} customers after the warm-up; seed {seed}",
        f"The column +- is the half width of the {level:.0%} interval, with a ! when it misses the theory.",
    ]


def compare_report(
    loads: Sequence[float],
    servers: int,
    law: str,
    runs: int,
    customers: int,
    level: float,
    seed: int,
    style: Style,
) -> list[str]:
    rows, everything, waits, exact = [], [], [], []
    for load in loads:
        queue = queue_at(load, law, 1.0, servers)
        found = compare(queue, runs, customers, seed)
        rows += estimate_rows(f"{load:g}", found, level)
        everything += found
        waits.append(found[0].simulated)
        exact.append(found[0].exact)
    return [
        f"{queue.name}: the simulation beside the formulas; a service takes 1 minute on average",
        *setting(runs, customers, level, seed),
        "",
        *table(("load", "measure", "theory", "simulated", "+- "), rows, style),
        "",
        *verdicts(everything, level, style),
        "",
        "The waiting time against the load (| is the formula)",
        *bars([f"{load:g}" for load in loads], waits, exact),
    ]


def services_report(
    load: float, runs: int, customers: int, level: float, seed: int, style: Style
) -> list[str]:
    """One server, the same arrivals and the same mean, and four kinds of service."""
    rows, everything, waits, exact = [], [], [], []
    for law in services.LAWS:
        queue = queue_at(load, law)
        one = compare(queue, runs, customers, seed)[0]
        everything.append(one)
        rows.append(
            (
                queue.name,
                law,
                f"{queue.service.variation:g}",
                value(one.exact),
                value(one.simulated),
                number(one.half(level)) + (" " if one.holds(level) else "!"),
            )
        )
        waits.append(one.simulated)
        exact.append(one.exact)
    header = ("queue", "service", "variation", "Wq, theory", "simulated", "+- ")
    return [
        f"One server with a load of {load:g}, and services of 1 minute on average, with more or less luck in them",
        *setting(runs, customers, level, seed),
        "",
        *table(header, rows, style),
        "",
        *verdicts(everything, level, style),
        "",
        "The waiting time (| is the Pollaczek-Khinchine formula)",
        *bars(list(services.LAWS), waits, exact),
    ]


# The beginning


def empty_report(
    loads: Sequence[float],
    instants: Sequence[float],
    runs: int,
    seed: int,
    style: Style,
) -> list[str]:
    """How many customers are inside a queue that opened empty, by the exact chain and by simulation."""
    rows, notes = [], []
    for load in loads:
        queue = queue_at(load)
        exact = transient.means(queue.arrival_rate, 1.0, 1, instants)
        seen = inside_at(queue, list(instants), runs, seed)
        errors = seen.std(axis=0, ddof=1) / math.sqrt(runs)
        for k, time in enumerate(instants):
            steady = queue.theory.number_inside
            rows.append(
                (
                    f"{load:g}" if k == 0 else "",
                    f"{time:g}",
                    number(exact[k]),
                    number(seen[:, k].mean()),
                    number(errors[k]),
                    percent(exact[k] / steady) if load < 1 else "-",
                )
            )
        if load < 1:
            notes.append(
                f"Load {load:g}: the steady state has {number(queue.theory.number_inside)} inside. "
                f"The warm-up of the other commands ends at {queue.warm_up:.0f} minutes."
            )
        else:
            notes.append(f"Load {load:g}: {endless(queue)}")
    header = (
        "load",
        "minute",
        "exact",
        "simulated",
        "std. error",
        "of the steady state",
    )
    return [
        f"Customers inside an M/M/1 queue that opens empty: the exact mean, and the mean of {runs} runs with seed {seed}",
        "",
        *table(header, rows, style),
        "",
        *notes,
    ]


# Intervals


def mistakes_report(
    load: float, count: int, level: float, seed: int, style: Style
) -> list[str]:
    found = mistakes.study(load, count, level, seed)
    truth = theory.mmc(load, 1.0).waiting
    rows = [
        (
            one.name,
            number(one.mean),
            number(one.half),
            percent(one.covered),
            percent(one.error),
        )
        for one in found
    ]
    header = ("recipe", "mean Wq", "+-", "holds it", "std. error")
    return [
        f"M/M/1 at a load of {load:g}, where the mean wait is {number(truth)}",
        f"{count} experiments with {mistakes.CUSTOMERS:,} customers each, the same for every recipe; seed {seed}",
        "",
        *table(header, rows, style),
        "",
        f"Promised: {level:.0%}. The first recipe has to hold it {percent(mistakes.pretended_coverage(load, level))} "
        + "of the times, by the formula for a long run.",
    ]


def coverage_report(
    loads: Sequence[float],
    customers: Sequence[int],
    count: int,
    level: float,
    seed: int,
    style: Style,
) -> list[str]:
    rows = []
    for load in loads:
        for k, size in enumerate(customers):
            one = mistakes.coverage(load, size, count, level, seed)
            rows.append(
                (
                    f"{load:g}" if k == 0 else "",
                    one.name,
                    number(one.mean),
                    number(one.half),
                    percent(one.covered),
                    percent(one.error),
                )
            )
    header = ("load", "customers", "mean Wq", "+-", "holds it", "std. error")
    return [
        f"How often the {level:.0%} interval of the mean wait holds it, in {count} experiments of {mistakes.RUNS} runs",
        f"M/M/1, with the warm-up thrown away; seed {seed}",
        "",
        *table(header, rows, style),
    ]


def plan_report(
    loads: Sequence[float], precision: float, level: float, servers: int, style: Style
) -> list[str]:
    """How long is long enough, by the exact variance and not by trying."""
    z = z_value(level)
    rows = []
    for load in loads:
        queue = queue_at(load, servers=servers)
        rows.append(
            (
                f"{load:g}",
                number(queue.theory.number_inside),
                f"{math.ceil(queue.arrival_rate * queue.warm_up):,}",
                f"{theory.needed_customers(load, precision, z, servers):,}",
            )
        )
    header = ("load", "inside L", "warm-up", "customers")
    return [
        f"M/M/{servers}: customers until the {level:.0%} interval of L is within {precision:.0%} of it",
        "",
        *table(header, rows, style),
        "",
        "Close to a load of 1 the customers grow like 1 / (1 - load)^2. The warm-up is for each run, and is added to them.",
    ]


# The files of the CPU scheduler


def workload_report(
    processes: list[workload.Process], servers: int, source: str, style: Style
) -> list[str]:
    result, customers = workload.serve(processes, servers)
    one = result.simulation
    rows = [
        (
            process.name,
            str(process.arrival),
            str(process.burst),
            str(one.server[k] + 1),
            str(one.started[k]),
            str(one.finished[k]),
            str(result.waits[k]),
        )
        for process, k in zip(processes, customers, strict=True)
    ]
    header = ("process", "arrival", "burst", "server", "start", "finish", "waiting")
    return [
        f"{source}: {times(len(processes), 'customer')}, {times(servers, 'server')}, first come, first served",
        "",
        *(table(header, rows, style) if len(rows) <= 40 else ["(too many to list)"]),
        "",
        f"waiting time {engine.mean(result.waits):.2f} on average, time inside {engine.mean(result.sojourns):.2f}",
        f"busy for {percent(result.utilisation)} of the {one.clock} units of time; "
        + f"{result.queue_length:.2f} in the line on average",
    ]


# Charts in Mermaid, for the concept note


def charts(seed: int) -> dict[str, str]:
    loads = [k / 10 for k in range(1, 10)]
    exact = [theory.mmc(load, 1.0).waiting for load in loads]
    seen = [compare(queue_at(load), 20, 5000, seed)[0].simulated for load in loads]
    servers = (1, 2, 5)
    lines = [[theory.mmc(c * load, 1.0, c).waiting for load in loads] for c in servers]
    queue = queue_at(0.8)
    instants = list(range(50, 501, 50))
    path = transient.means(queue.arrival_rate, 1.0, 1, instants)
    return {
        "waiting": xychart(
            "M/M/1: waiting time, 20 runs and the formula",
            "load",
            [f"{load:g}" for load in loads],
            "services",
            [("bar", seen), ("line", exact)],
            2,
        ),
        "servers": xychart(
            "Waiting time with 1, 2 and 5 servers",
            "load of each server",
            [f"{load:g}" for load in loads],
            "services",
            [("line", one) for one in lines],
            2,
        ),
        "beginning": xychart(
            "M/M/1 at a load of 0.8, from empty",
            "minute",
            [str(time) for time in instants],
            "mean number inside",
            [("line", path.tolist()), ("line", [4.0] * len(instants))],
            2,
        ),
    }
