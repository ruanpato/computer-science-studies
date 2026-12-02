"""Crashes a workload at every point where it can crash, and checks what comes back.

The points are the moments just before each operation on the disk: a record that goes to the log, a
flush, a block, a sync, the place of a checkpoint. The memory is always lost. Of what was on its way
to the disk, several parts are tried, because a real crash may leave any of them.

The right answer does not come from the log: the workload runs once without a crash, and the values
after each of its commits are written down. After a crash and a recovery, the database has to be as
it was after one of those commits: not before the last one that was answered.
"""

from collections.abc import Collection, Iterator
from dataclasses import dataclass

from transactions.disk import Crash, Disk
from transactions.records import Commit, Value, read_entries
from transactions.recovery import Report, recover
from transactions.scenario import Session
from transactions.scheduler import Event

Values = dict[str, Value]


class OperationCounter:
    """Counts the operations on the disk, and raises Crash just before one of them."""

    def __init__(self, crash_before: int | None = None) -> None:
        self.names: list[str] = []
        self.crash_before = crash_before

    def __call__(self, operation: str) -> None:
        if len(self.names) == self.crash_before:
            raise Crash(operation)
        self.names.append(operation)


@dataclass
class Workload:
    """A scenario without crashes, and what a run of it that did not crash gave."""

    lines: list[str]
    broken_rules: Collection[str]
    buffer_size: int
    keys: list[str]
    operations: list[str]  # on the disk, each of them a point to crash before
    during: list[str]  # the line that each operation belongs to
    commits: list[str]
    states: list[Values]  # after 0, 1, 2... commits


def measure(lines: list[str], broken_rules: Collection[str] = ()) -> Workload:
    """Runs a workload without a crash, and writes down the values after each commit."""
    written: dict[str, Values] = {}
    commits: list[tuple[str, Values]] = []

    def observe(event: Event) -> None:
        if event.kind != "done" or event.step is None:
            return
        if event.step.kind == "b":
            written[event.transaction] = {}
        elif event.step.kind == "w":
            written[event.transaction][event.step.key] = event.value
        elif event.step.kind == "c":
            commits.append((event.transaction, written[event.transaction]))

    counter = OperationCounter()
    during: list[str] = []
    session = Session(broken_rules=broken_rules, observe=observe)
    initial: Values = {}
    for line in lines:
        if not prepares(line):
            session.disk.before = counter
        session.execute(line)
        during += [line] * (len(counter.names) - len(during))
        if line.startswith("set"):
            initial |= session.values()
    states = [{key: initial.get(key) for key in sorted(session.keys)}]
    for _, values in commits:
        states.append(states[-1] | values)
    return Workload(
        lines,
        broken_rules,
        session.buffer_size,
        sorted(session.keys),
        counter.names,
        during,
        [name for name, _ in commits],
        states,
    )


def prepares(line: str) -> bool:
    """Says if a line is about what comes before the first transaction."""
    return not line.strip() or line.startswith(("#", "set", "buffer", "locks", "break"))


def run_until(workload: Workload, point: int) -> tuple[Disk, int]:
    """Runs a workload and crashes before an operation, or after the last one.

    Returns the disk and how many commits were answered.
    """
    session = Session(broken_rules=workload.broken_rules)
    counter = OperationCounter(point)
    for line in workload.lines:
        if not prepares(line):
            session.disk.before = counter
        try:
            session.execute(line)
        except Crash:
            break
    return session.disk, len(session.answered)


def survivors(disk: Disk, thorough: bool = True) -> Iterator[tuple[str, int, list[str]]]:
    """Parts of what was on its way that a crash may keep: a name, bytes of the log, and blocks."""
    size, moving = len(disk.moving_log), list(disk.moving_blocks)
    yield "nothing", 0, []
    if not thorough:
        return
    if moving:
        yield "all the blocks", 0, moving
    if size:
        yield "the log", size, []
        yield "the log, but for its last byte", size - 1, moving
        yield "half of the log", size // 2, moving[::2]
    if len(moving) > 1:
        yield "some blocks", 0, moving[1::2]
    if size and moving:
        yield "everything", size, moving


@dataclass(frozen=True)
class Result:
    """One crash and its recovery."""

    point: int
    during: str  # the line of the workload
    operation: str  # the one that did not happen
    kept: str
    answered: int  # commits that the workload had an answer for
    found: int  # commits whose records survived
    values: Values
    report: Report
    problem: str = ""


def check(workload: Workload, point: int, kept: str, answered: int, disk: Disk) -> Result:
    """Recovers a disk and compares the values with those of the run that did not crash."""
    commits = [e for e in read_entries(disk.log, 0) if isinstance(e.record, Commit)]
    engine, report = recover(disk, workload.buffer_size, workload.broken_rules)
    values = {key: engine.peek(key) for key in workload.keys}
    problem = ""
    if len(commits) < answered:
        lost = ", ".join(workload.commits[len(commits) : answered])
        problem = f"a commit that was answered is gone: {lost}"
    elif values != workload.states[len(commits)]:
        wrong = [key for key in values if values[key] != workload.states[len(commits)][key]]
        problem = "wrong values in " + ", ".join(wrong)
    elif engine.active:
        problem = "a transaction is still active"
    end = point == len(workload.operations)
    during = "" if end else workload.during[point]
    operation = "the end" if end else workload.operations[point]
    found = len(commits)
    return Result(point, during, operation, kept, answered, found, values, report, problem)


def crash_everywhere(workload: Workload, thorough: bool = True) -> Iterator[Result]:
    """Crashes at every point and recovers, for every part that may survive."""
    for point in range(len(workload.operations) + 1):
        disk, answered = run_until(workload, point)
        for kept, log_bytes, blocks in survivors(disk, thorough):
            yield check(workload, point, kept, answered, disk.crash(log_bytes, blocks))


def crash_in_recovery(workload: Workload, disk: Disk) -> Iterator[Disk]:
    """Crashes the recovery of a disk at every point, and gives every disk that may be left."""
    point = 0
    while True:
        again = disk.crash()
        again.before = OperationCounter(point)
        try:
            recover(again, workload.buffer_size, workload.broken_rules)
        except Crash:
            for _, log_bytes, blocks in survivors(again):
                yield again.crash(log_bytes, blocks)
            point += 1
        else:
            return
