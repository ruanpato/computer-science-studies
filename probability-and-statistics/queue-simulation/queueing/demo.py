"""A scripted session: nine scenes at the counter of the Department of Lost Umbrellas, each one checked.

It stops with exit status 1 at the first check that fails.
"""

import math
from typing import TextIO

import numpy as np

from markov.render import Style
from queueing import (
    ROOT,
    animation,
    engine,
    mistakes,
    recursion,
    report,
    theory,
    transient,
    workload,
)
from queueing.experiment import Queue, compare, draw, inside_at, queue_at

SEED = 2026
SCHEDULER = ROOT / "operating-systems/cpu-scheduling"
# What `schedule run --policy fcfs --csv` printed; c-checks/ says whether it still does.
SAVED = ROOT / "probability-and-statistics/queue-simulation/tests/cpu-scheduling"


def play(out: TextIO, style: Style) -> int:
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

    def opened(queue: Queue, customers: int) -> engine.Simulation:
        arrivals, work, _ = draw(queue, 0.0, customers, SEED)
        return engine.Simulation(
            queue.servers,
            arrivals[:customers].tolist(),
            work[:customers].tolist(),
        )

    title("The event loop")
    say(
        "The Department of Lost Umbrellas opens two counters. The program knows a few future events, takes the first one,",
        "moves the clock to it, and writes down what will follow from it.",
    )
    two = Queue(1.6, servers=2)
    one = opened(two, 13)
    show(animation.event_table(one, 12, style))
    result = one.run()
    again = recursion.kiefer_wolfowitz(2, one.arrivals, one.services)
    if not check(
        np.allclose(result.waits, again, atol=1e-9),
        "another algorithm, without events, finds the same waits",
    ):
        return 1

    title("The queue, drawn")
    say("The same morning, as the command watch shows it, one picture per event.")
    one = opened(two, 13)
    for _ in range(7):
        one.step()
    animation.watch(one, 4, 0.0, out, style)
    if not check(
        one.inside == len(one.line) + sum(server not in one.free for server in (0, 1)),
        "everybody inside is either in the line or at a counter",
    ):
        return 1

    title("A whole day, counted twice")
    single = Queue(0.8)
    show(report.run_report(single, 2000, SEED, style))
    one = opened(single, 2000)
    result = one.run()
    by_customers = math.fsum(result.sojourns)
    by_clock = result.number_inside * result.observed
    if not check(
        math.isclose(by_clock, by_customers, rel_tol=1e-9),
        "Little's law: the minutes of the clock and the minutes of the customers are the same minutes",
    ):
        return 1

    title("The simulation beside the formulas")
    everything = []
    for servers in (1, 3):
        show(
            report.compare_report(
                (0.5, 0.8), servers, "exponential", 20, 8000, 0.95, SEED, style
            )
        )
        for load in (0.5, 0.8):
            everything += compare(queue_at(load, servers=servers), 20, 8000, SEED)
    if not check(
        all(found.agrees for found in everything),
        "the waits, the lengths and the use of the counters are where the theory puts them",
    ):
        return 1

    title("How many counters?")
    say(
        "Rain is expected: 2.4 people a minute. The formulas answer without a simulation."
    )
    show(report.theory_report(2.4, 1.0, (2, 3, 4, 5), style))
    waits = [theory.mmc(2.4, 1.0, c).waiting for c in (2, 3, 4, 5)]
    if not check(
        math.isinf(waits[0]) and waits[1] > 5 * waits[2],
        "two counters never catch up, three do, and the fourth cuts the wait to a sixth",
    ):
        return 1

    title("The same work, with more or less luck")
    say(
        "A service takes one minute on average. For a vending machine it always does, and for people with every form since",
        "1987 it does not.",
    )
    show(report.services_report(0.8, 20, 8000, 0.95, SEED, style))
    found = {
        law: compare(queue_at(0.8, law), 20, 8000, SEED)[0]
        for law in ("exponential", "constant", "erlang", "mixture")
    }
    if not check(
        all(one.agrees for one in found.values())
        and found["constant"].exact * 2 == found["exponential"].exact,
        "the Pollaczek-Khinchine formula holds, and half of the wait of M/M/1 comes from the luck in the services",
    ):
        return 1

    title("The doors open with nobody inside")
    times = [10.0, 100.0, 450.0]
    show(report.empty_report((0.8, 1.0, 1.1), times, 200, SEED, style))
    good = True
    for load in (0.8, 1.0, 1.1):
        exact = transient.means(load, 1.0, 1, times)
        seen = inside_at(queue_at(load), times, 200, SEED)
        errors = seen.std(axis=0, ddof=1) / math.sqrt(len(seen))
        good &= bool((np.abs(seen.mean(axis=0) - exact) < 4.5 * errors).all())
    if not check(
        good,
        "the simulation follows the exact mean: to a limit below a load of 1, and to none from 1 on",
    ):
        return 1

    title("Five ways to write an interval")
    show(report.mistakes_report(0.8, 300, 0.95, SEED, style))
    held = [one.covered for one in mistakes.study(0.8, 300, 0.95, SEED)]
    if not check(
        max(held[:2]) < 0.3 and min(held[3:]) > 0.85,
        "neighbours wait alike and the room opens empty; runs after a warm-up, or long batches, know it",
    ):
        return 1

    title("The office microwave")
    say(
        "A line of the CPU scheduler of this repository is a line of customers too: five lunches and one microwave.",
    )
    lunches = workload.read(SCHEDULER / "workloads/office-microwave.txt")
    show(workload.csv(lunches))
    show(report.workload_report(lunches, 2, "With a second microwave", style))
    saved = (SAVED / "office-microwave.csv").read_text(encoding="utf-8")
    if not check(
        workload.csv(lunches) == saved.splitlines(),
        "the simulated line gives the times of schedule run --policy fcfs, byte for byte",
    ):
        return 1

    print(style.bold(f"All {scene} scenes passed."), file=out)
    return 0
