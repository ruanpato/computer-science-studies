"""Transactions on a key-value database, with an undo/redo log.

Changes are made in memory. The blocks go to the disk when there is no room for them, when a
checkpoint asks, or when somebody calls write_back(): before a commit or long after it. So after a
crash the disk may have changes of transactions that did not end, and may miss changes of
transactions that did. Three rules make it possible to repair both:

- write-ahead: the record of a change is safe before the block of its key goes to the disk;
- force at commit: a commit is answered only after its record is safe;
- a checkpoint ends only after the blocks that had changes when it started are safe.
"""

import json
from collections import OrderedDict
from collections.abc import Collection
from dataclasses import dataclass, field

from transactions.disk import Disk
from transactions.records import (
    Abort,
    CheckpointEnd,
    CheckpointStart,
    Commit,
    Compensation,
    Record,
    Start,
    Update,
    Value,
    encode,
)

# The rules that an engine can be told to break, to see what goes wrong without them.
WRITE_AHEAD = "write-ahead"
FORCE_AT_COMMIT = "force-at-commit"
SYNC_AT_CHECKPOINT = "sync-at-checkpoint"
RULES = (WRITE_AHEAD, FORCE_AT_COMMIT, SYNC_AT_CHECKPOINT)


class EngineError(Exception):
    """A request that makes no sense, such as a write of a transaction that did not begin."""


@dataclass
class Frame:
    """The block of a key in memory."""

    value: Value
    changed: bool = False  # since it was read from the disk or written to it
    log_end: int = 0  # the log has to be safe up to here before the block goes to the disk


@dataclass
class Transaction:
    start: int  # the position of its Start
    updates: list[tuple[int, Update]] = field(default_factory=list)


class Engine:
    """Runs transactions. It does not lock anything: transactions.locks does."""

    def __init__(
        self, disk: Disk, buffer_size: int = 4, broken_rules: Collection[str] = ()
    ) -> None:
        if buffer_size < 1:
            raise EngineError("the buffer needs room for at least one block")
        self.disk = disk
        self.buffer_size = buffer_size
        self.broken_rules = broken_rules
        self.buffer: OrderedDict[str, Frame] = OrderedDict()  # the one used the longest ago first
        self.active: dict[str, Transaction] = {}
        self.checkpoint: tuple[int, list[str]] | None = None  # its start, and the blocks to write

    # Transactions

    def begin(self, name: str) -> None:
        if name in self.active:
            raise EngineError(f"{name} already began")
        self.active[name] = Transaction(self.append(Start(name)))

    def read(self, name: str, key: str) -> Value:
        self._transaction(name)
        return self.frame(key).value

    def write(self, name: str, key: str, value: Value) -> None:
        transaction = self._transaction(name)
        update = Update(name, key, self.frame(key).value, value)
        position = self.append(update)
        transaction.updates.append((position, update))
        self.change(key, value)

    def commit(self, name: str) -> None:
        """When this returns, the changes survive any crash."""
        self._transaction(name)
        self.append(Commit(name))
        if FORCE_AT_COMMIT not in self.broken_rules:
            self.disk.flush_log()
        del self.active[name]

    def abort(self, name: str) -> None:
        """Undoes the changes of a transaction, from the last one to the first."""
        for position, update in reversed(self._transaction(name).updates):
            self.compensate(position, update)
        self.append(Abort(name))
        del self.active[name]

    def _transaction(self, name: str) -> Transaction:
        if name not in self.active:
            raise EngineError(f"{name} did not begin, or already ended")
        return self.active[name]

    # Checkpoints

    def start_checkpoint(self) -> None:
        """Transactions can go on between the start and the end of a checkpoint."""
        if self.checkpoint is not None:
            raise EngineError("a checkpoint already started")
        active = {name: transaction.start for name, transaction in self.active.items()}
        start = self.append(CheckpointStart(active))
        self.checkpoint = start, [key for key, frame in self.buffer.items() if frame.changed]

    def end_checkpoint(self) -> None:
        if self.checkpoint is None:
            raise EngineError("no checkpoint started")
        start, keys = self.checkpoint
        for key in keys:
            if key in self.buffer:  # otherwise it was written when it left the buffer
                self.write_back(key)
        if SYNC_AT_CHECKPOINT not in self.broken_rules:
            self.disk.sync_blocks()
        self.append(CheckpointEnd(start))
        self.disk.flush_log()
        self.disk.write_checkpoint(start)
        self.checkpoint = None

    # The log and the buffer

    def append(self, record: Record) -> int:
        return self.disk.append_log(encode(record))

    def compensate(self, position: int, update: Update) -> None:
        self.append(Compensation(update.transaction, update.key, update.old, position))
        self.change(update.key, update.old)

    def change(self, key: str, value: Value, log_end: int | None = None) -> None:
        """Changes a key in memory. Its record is already in the log, which ends at log_end."""
        frame = self.frame(key)
        frame.value = value
        frame.changed = True
        frame.log_end = self.disk.log_size if log_end is None else log_end

    def frame(self, key: str) -> Frame:
        if key not in self.buffer:
            while len(self.buffer) >= self.buffer_size:
                self.write_back(next(iter(self.buffer)))
                self.buffer.popitem(last=False)
            block = self.disk.read_block(key)
            self.buffer[key] = Frame(None if block is None else json.loads(block))
        self.buffer.move_to_end(key)
        return self.buffer[key]

    def peek(self, key: str) -> Value:
        """The value of a key, for who looks from outside: it does not move any block."""
        if key in self.buffer:
            return self.buffer[key].value
        block = self.disk.moving_blocks.get(key, self.disk.safe_blocks.get(key))
        return None if block is None else json.loads(block)

    def write_back(self, key: str) -> None:
        """Writes the block of a key to the disk, if it changed."""
        frame = self.buffer.get(key)
        if frame is None or not frame.changed:
            return
        if frame.log_end > len(self.disk.safe_log) and WRITE_AHEAD not in self.broken_rules:
            self.disk.flush_log()
        self.disk.write_block(key, json.dumps(frame.value, ensure_ascii=False).encode())
        frame.changed = False
