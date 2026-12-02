"""Takes given schedules through strict two-phase locking, one or all that the transactions can have."""

from collections.abc import Iterator
from dataclasses import dataclass

from transactions.disk import Disk
from transactions.engine import Engine
from transactions.schedule import Operation, Schedule, serial_order, transactions_of
from transactions.scheduler import Event, Scheduler, Step
from transactions.view import show_locks


@dataclass(frozen=True)
class Row:
    """What happened at a moment: the transaction, what it did, and the locks after it."""

    transaction: str
    text: str
    locks: str


@dataclass(frozen=True)
class Outcome:
    """What two-phase locking made of a schedule."""

    asked: Schedule
    done: Schedule
    rows: list[Row]
    waits: int
    deadlocks: int


def step_of(operation: Operation) -> Step:
    """Each write has a value that says who wrote it."""
    name = operation.transaction
    return Step(operation.kind, name, operation.key, lambda seen: f"of {name}", str(operation))


def run_schedule(schedule: Schedule) -> Outcome:
    """Asks for the operations in the order of the schedule.

    A transaction that does not end in the schedule commits after the last operation.
    """
    rows: list[Row] = []
    counts = {"waits": 0, "deadlock": 0}
    scheduler = Scheduler(Engine(Disk()))

    def watch(event: Event) -> None:
        if event.kind in counts:
            counts[event.kind] += 1
        name, step = event.transaction, event.step
        if step is not None and step.kind == "b":
            return
        texts = {
            "done": str(step.text if step else ""),
            "waits": f"{step.text} waits" if step else "",
            "later": f"({step.text})" if step else "",
            "dropped": f"{step.text} dropped" if step else "",
            "deadlock": "deadlock: " + ", ".join(event.others),
            "victim": f"a{name.removeprefix('T')}",
        }
        rows.append(Row(name, texts[event.kind], show_locks(scheduler.locks)))

    scheduler.watch = watch
    started: set[str] = set()
    ended = {operation.transaction for operation in schedule if not operation.key}
    ends = [Operation("c", name) for name in transactions_of(schedule) if name not in ended]
    for operation in [*schedule, *ends]:
        if operation.transaction not in started:
            started.add(operation.transaction)
            scheduler.run(Step("b", operation.transaction))
        scheduler.run(step_of(operation))
    return Outcome(schedule, scheduler.history, rows, counts["waits"], counts["deadlock"])


def interleavings(programs: list[Schedule]) -> Iterator[Schedule]:
    """Every way to mix the operations of the transactions, each one in its own order."""
    if not any(programs):
        yield []
        return
    for i, program in enumerate(programs):
        if program:
            rest = [*programs[:i], program[1:], *programs[i + 1 :]]
            for following in interleavings(rest):
                yield [program[0], *following]


def programs_of(schedule: Schedule) -> list[Schedule]:
    """The operations of each transaction, with a commit at the end when there is none."""
    programs = []
    for name in transactions_of(schedule):
        program = [operation for operation in schedule if operation.transaction == name]
        if program[-1].key:
            program.append(Operation("c", name))
        programs.append(program)
    return programs


@dataclass
class Census:
    """How many of the ways to mix some transactions are of each kind."""

    total: int = 0
    serialisable: int = 0
    as_asked: int = 0  # two-phase locking did them in the order asked
    delayed: int = 0  # something waited, and no transaction was aborted
    deadlocked: int = 0
    blocked_though_serialisable: int = 0  # serialisable as asked, and not done in that order
    broken: int = 0  # the result of two-phase locking is not serialisable: it must not happen


def take_census(schedule: Schedule) -> Census:
    census = Census()
    for asked in interleavings(programs_of(schedule)):
        outcome = run_schedule(asked)
        serialisable = serial_order(asked) is not None
        census.total += 1
        census.serialisable += serialisable
        census.as_asked += outcome.done == asked
        census.deadlocked += outcome.deadlocks > 0
        census.delayed += outcome.waits > 0 and outcome.deadlocks == 0
        census.blocked_though_serialisable += serialisable and outcome.done != asked
        census.broken += serial_order(outcome.done) is None
    return census
