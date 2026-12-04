"""The queue as it moves: one picture per event, made of ASCII text, and the event loop as a table."""

import math
import time
from collections.abc import Iterator
from typing import TextIO

from markov.render import Style, table
from queueing.engine import Simulation, mean
from queueing.events import Event, Kind

SHOWN = 30  # customers drawn in the line before the rest is only counted
BAR = 20


def instant(value: float) -> str:
    return f"{value:.2f}"


def what(event: Event, one: Simulation) -> str:
    """One sentence about an event that has just happened."""
    customer, number = one.server[event.customer], event.customer + 1
    if event.kind == Kind.DEPARTURE:
        return f"customer {number} leaves counter {customer + 1}"
    if customer >= 0:
        return f"customer {number} arrives and goes to counter {customer + 1}"
    return f"customer {number} arrives and joins the line"


def counters(one: Simulation) -> Iterator[str]:
    """What each counter is doing, with a bar for the part of the service that is done."""
    busy = {
        one.server[event.customer]: event
        for event in one.events.waiting()
        if event.kind == Kind.DEPARTURE
    }
    for server in range(one.servers):
        if server not in busy:
            yield f"counter {server + 1}  [{'':{BAR}}]  free"
            continue
        event = busy[server]
        start = one.started[event.customer]
        share = (one.clock - start) / (event.time - start) if event.time > start else 1
        bar = "#" * math.floor(share * BAR)
        yield f"counter {server + 1}  [{bar:.<{BAR}}]  customer {event.customer + 1}, until {instant(event.time)}"


def picture(event: Event, one: Simulation, style: Style) -> list[str]:
    line = [str(customer + 1) for customer in list(one.line)[:SHOWN]]
    if len(one.line) > SHOWN:
        line.append(f"and {len(one.line) - SHOWN} more")
    served = [
        s - a
        for s, a in zip(one.started, one.arrivals, strict=True)
        if not math.isnan(s)
    ]
    return [
        style.bold(f"{instant(one.clock):>8}  {what(event, one)}"),
        *(f"          {text}" for text in counters(one)),
        f"          line       {' '.join(line) if line else '(nobody)'}",
        f"          so far     {len(served)} called, after {instant(mean(served))} of waiting on average",
    ]


def watch(
    one: Simulation, events: int, delay: float, out: TextIO, style: Style
) -> None:
    """Draws the queue after each event. On a terminal each picture covers the last one, and with a delay they move."""
    moving = delay > 0 and out.isatty()
    for _ in range(events):
        if len(one.events) == 0:
            break
        event = one.step()
        if moving:
            out.write("\033[H\033[J")
        print("\n".join(picture(event, one, style)), file=out)
        if moving:
            out.flush()
            time.sleep(delay)
        else:
            print(file=out)


def event_table(one: Simulation, events: int, style: Style) -> list[str]:
    """The event loop, one line for each turn: the event that was taken, what it did, and the list it left."""
    rows = []
    for _ in range(events):
        if len(one.events) == 0:
            break
        event = one.step()
        left = ", ".join(
            f"{instant(other.time)} {other.kind.name[0]}{other.customer + 1}"
            for other in one.events.waiting()
        )
        rows.append(
            (
                instant(one.clock),
                f"{event.kind.name[0]}{event.customer + 1}",
                str(one.servers - len(one.free)),
                str(len(one.line)),
                left or "(empty)",
            )
        )
    width = max((len(row[-1]) for row in rows), default=0)
    padded = [(*row[:-1], f"{row[-1]:<{width}}") for row in rows]
    header = ("clock", "event", "busy", "in line", f"{'event list':<{width}}")
    return [
        line.rstrip()
        for line in [
            *table(header, padded, style),
            "",
            "A3 is the arrival of customer 3, and D3 is the departure.",
        ]
    ]
