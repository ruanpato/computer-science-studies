"""What happens after a crash, before any new transaction.

1. Analysis: read the log from the last checkpoint, and from the start of the transactions that it
   found unfinished. Those that have neither a commit nor an abort are the losers.
2. Redo: repeat every change from the checkpoint on, of every transaction, in the order of the log.
   The memory is then as it was at the crash, unfinished changes included.
3. Undo: take back the changes of the losers, from the last to the first, and write that down too.
   A change that was already taken back before the crash is not taken back again.

It may crash in the middle and start again any number of times: repeating a change gives the same
value, and what was undone is in the log.
"""

from collections.abc import Callable, Collection
from dataclasses import dataclass, field

from transactions.disk import Disk
from transactions.engine import Engine
from transactions.records import (
    Abort,
    CheckpointStart,
    Commit,
    Compensation,
    Entry,
    Start,
    Update,
    read_entries,
)


@dataclass
class Report:
    """What a recovery found and did."""

    checkpoint: int | None
    read_from: int
    entries: list[Entry] = field(default_factory=list)
    cut_bytes: int = 0  # of a record that the crash cut
    winners: list[str] = field(default_factory=list)
    losers: list[str] = field(default_factory=list)
    repeated: int = 0
    undone: int = 0


def find_losers(entries: list[Entry], checkpoint: CheckpointStart | None) -> list[str]:
    """The transactions that did not end. The entries are those from the checkpoint on."""
    losers = [] if checkpoint is None else list(checkpoint.active)
    for entry in entries:
        match entry.record:
            case Start(name):
                losers.append(name)
            case Commit(name) | Abort(name):
                losers.remove(name)
    return losers


def recover(
    disk: Disk,
    buffer_size: int = 4,
    broken_rules: Collection[str] = (),
    watch: Callable[[str, Entry], None] = lambda phase, entry: None,
) -> tuple[Engine, Report]:
    """Repairs the database and returns an engine that goes on from there.

    watch is called with "redo" or "undo" and the entry, before each change.
    """
    engine = Engine(disk, buffer_size, broken_rules)
    log, redo_from = disk.log, disk.checkpoint or 0
    checkpoint = None
    read_from = redo_from
    if disk.checkpoint is not None:
        first = next(read_entries(log, redo_from), None)
        if first is None or not isinstance(first.record, CheckpointStart):
            raise ValueError(f"the log has no checkpoint at position {redo_from}")
        checkpoint = first.record
        read_from = min([redo_from, *checkpoint.active.values()])

    report = Report(disk.checkpoint, read_from, list(read_entries(log, read_from)))
    end = report.entries[-1].end if report.entries else read_from
    if end < len(log):
        report.cut_bytes = len(log) - end
        disk.cut_log(end)

    after = [entry for entry in report.entries if entry.position >= redo_from]
    losers = find_losers(after, checkpoint)
    report.losers = list(losers)
    report.winners = [
        entry.record.transaction for entry in after if isinstance(entry.record, Commit)
    ]

    for entry in after:
        if isinstance(entry.record, Update | Compensation):
            watch("redo", entry)
            engine.change(entry.record.key, entry.record.new, entry.end)
            report.repeated += 1

    already_undone = {
        entry.record.undoes for entry in report.entries if isinstance(entry.record, Compensation)
    }
    for entry in reversed(report.entries):
        record = entry.record
        if not isinstance(record, Start | Update) or record.transaction not in losers:
            continue
        if isinstance(record, Update) and entry.position not in already_undone:
            watch("undo", entry)
            engine.compensate(entry.position, record)
            report.undone += 1
        elif isinstance(record, Start):
            # What comes before the start is of an older transaction with the same name, if of any.
            engine.append(Abort(record.transaction))
            losers.remove(record.transaction)

    # The next recovery can start here.
    engine.start_checkpoint()
    engine.end_checkpoint()
    return engine, report
