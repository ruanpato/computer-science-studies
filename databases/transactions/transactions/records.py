"""The records of the log, and how they become bytes.

A record is one line: the CRC-32 of the rest in eight hexadecimal digits, a space, and a JSON
object. Its position is the number of its first byte in the log, which is also its name: a record
that came later has a larger position.
"""

import json
import zlib
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from typing import ClassVar

# None means that the key does not exist.
Value = int | str | None


@dataclass(frozen=True)
class Start:
    kind: ClassVar[str] = "start"
    transaction: str


@dataclass(frozen=True)
class Update:
    """A change of a key. The old value is there to undo it, and the new one to redo it."""

    kind: ClassVar[str] = "update"
    transaction: str
    key: str
    old: Value
    new: Value


@dataclass(frozen=True)
class Compensation:
    """The undoing of a change. It is only repeated: undoing is never undone."""

    kind: ClassVar[str] = "compensation"
    transaction: str
    key: str
    new: Value
    undoes: int  # the position of the Update


@dataclass(frozen=True)
class Commit:
    kind: ClassVar[str] = "commit"
    transaction: str


@dataclass(frozen=True)
class Abort:
    """The end of a transaction whose changes were all undone."""

    kind: ClassVar[str] = "abort"
    transaction: str


@dataclass(frozen=True)
class CheckpointStart:
    """The changes before this record are on the disk when the checkpoint ends."""

    kind: ClassVar[str] = "checkpoint-start"
    active: dict[
        str, int
    ]  # the unfinished transactions, with the position of the Start of each one


@dataclass(frozen=True)
class CheckpointEnd:
    kind: ClassVar[str] = "checkpoint-end"
    start: int


Record = Start | Update | Compensation | Commit | Abort | CheckpointStart | CheckpointEnd
KINDS: dict[str, type[Record]] = {
    cls.kind: cls
    for cls in (Start, Update, Compensation, Commit, Abort, CheckpointStart, CheckpointEnd)
}


@dataclass(frozen=True)
class Entry:
    """A record in its place."""

    position: int
    end: int
    record: Record


def encode(record: Record) -> bytes:
    text = json.dumps({"kind": record.kind, **asdict(record)}, ensure_ascii=False).encode()
    return b"%08x %s\n" % (zlib.crc32(text), text)


def decode(line: bytes) -> Record | None:
    """The record of a line, or None when the line is cut or changed."""
    if len(line) < 10 or not line.endswith(b"\n"):
        return None
    text = line[9:-1]
    if line[:9] != b"%08x " % zlib.crc32(text):
        return None
    fields = json.loads(text)
    return KINDS[fields.pop("kind")](**fields)


def read_entries(log: bytes, position: int) -> Iterator[Entry]:
    """The records from a position on. They end at the first one that is cut or changed."""
    while position < len(log):
        newline = log.find(b"\n", position)
        end = len(log) if newline < 0 else newline + 1
        record = decode(log[position:end])
        if record is None:
            return
        yield Entry(position, end, record)
        position = end
