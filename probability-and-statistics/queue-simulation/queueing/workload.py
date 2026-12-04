"""The workload files of operating-systems/cpu-scheduling, read as a queue.

A process that waits for the CPU is a customer that waits for a server, and its burst is the service time. Under first come,
first served, the order of the line, both programs have to give the same times, down to the last unit.
"""

import re
from collections.abc import Iterable
from pathlib import Path
from typing import NamedTuple

from queueing.engine import Result, simulate

FIELDS = "name arrival burst [priority]"
NAME = re.compile(r"[A-Za-z0-9_.-]{1,15}")
# The ranges of the README of the scheduler.
LATEST, LONGEST, LEAST_URGENT, MOST_PROCESSES = 1_000_000_000, 10_000_000, 99, 10_000
COLUMNS = "process,arrival,burst,priority,start,finish,waiting,turnaround,response"


class Process(NamedTuple):
    name: str
    arrival: int
    burst: int
    priority: int = 0


def whole(text: str, what: str, low: int, high: int) -> int:
    if not (text.isascii() and text.isdigit() and low <= int(text) <= high):
        raise ValueError(
            f"the {what} '{text}' is not a whole number from {low} to {high}"
        )
    return int(text)


def read_line(line: str) -> Process | None:
    fields = line.partition("#")[0].split()
    if not fields:
        return None
    if not 3 <= len(fields) <= 4:
        raise ValueError(f"expected '{FIELDS}'")
    if not NAME.fullmatch(fields[0]):
        raise ValueError(
            f"the name '{fields[0]}' needs at most 15 letters, digits, '-', '_' or '.'"
        )
    arrival = whole(fields[1], "arrival time", 0, LATEST)
    burst = whole(fields[2], "burst time", 1, LONGEST)
    if len(fields) == 3:
        return Process(fields[0], arrival, burst)
    return Process(
        fields[0], arrival, burst, whole(fields[3], "priority", 0, LEAST_URGENT)
    )


def parse(lines: Iterable[str], source: str) -> list[Process]:
    """The processes in the order of the file. An error says in which line."""
    processes: list[Process] = []
    names: set[str] = set()
    for number, line in enumerate(lines, start=1):
        try:
            one = read_line(line)
        except ValueError as error:
            raise ValueError(f"{source}:{number}: {error}") from None
        if one is None:
            continue
        if one.name in names:
            raise ValueError(
                f"{source}:{number}: two processes are called '{one.name}'"
            )
        names.add(one.name)
        processes.append(one)
    if not processes:
        raise ValueError(f"{source}: no process; each line is '{FIELDS}'")
    if len(processes) > MOST_PROCESSES:
        raise ValueError(f"{source}: more than {MOST_PROCESSES} processes")
    if sum(one.burst for one in processes) > LONGEST:
        raise ValueError(f"{source}: the burst times add up to more than {LONGEST}")
    return processes


def read(path: Path) -> list[Process]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise ValueError(f"{path.as_posix()} could not be read") from None
    return parse(text.splitlines(), path.as_posix())


def line_up(processes: list[Process]) -> list[int]:
    """The places in the file, in the order of the line: by arrival, and by the file for those who arrive together."""
    return sorted(range(len(processes)), key=lambda k: processes[k].arrival)


def serve(processes: list[Process], servers: int = 1) -> tuple[Result, list[int]]:
    """The finished simulation, and which customer each process is."""
    order = line_up(processes)
    result = simulate(
        servers,
        [processes[k].arrival for k in order],
        [processes[k].burst for k in order],
    )
    customers = [0] * len(order)
    for customer, place in enumerate(order):
        customers[place] = customer
    return result, customers


def csv(processes: list[Process], servers: int = 1) -> list[str]:
    """The lines of `schedule run --policy fcfs --csv`. Nobody is interrupted, so the response time is the waiting time."""
    result, customers = serve(processes, servers)
    lines = [COLUMNS]
    for one, customer in zip(processes, customers, strict=True):
        start = result.simulation.started[customer]
        finish = result.simulation.finished[customer]
        wait, turnaround = start - one.arrival, finish - one.arrival
        cells = (*one, start, finish, wait, turnaround, wait)
        lines.append(",".join(map(str, cells)))
    return lines
