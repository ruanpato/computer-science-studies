"""How the program shows the log, the data, the locks and the schedules in a terminal."""

import os
import re
import sys
from collections.abc import Iterable, Sequence

from transactions.engine import Engine
from transactions.locks import LockManager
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
    read_entries,
)

CODES = {"bold": "1", "red": "31", "green": "32", "yellow": "33", "cyan": "36", "grey": "90"}


class Painter:
    """Colours a text, or leaves it as it is when colours are off."""

    def __init__(self, colors: bool) -> None:
        self.colors = colors

    def __call__(self, text: str, color: str) -> str:
        return f"\033[{CODES[color]}m{text}\033[0m" if self.colors else text


def wants_colors(no_color: bool) -> bool:
    return (
        not no_color
        and not os.environ.get("NO_COLOR")
        and os.environ.get("TERM") != "dumb"
        and sys.stdout.isatty()
    )


def visible_length(text: str) -> int:
    return len(re.sub(r"\033\[\d+m", "", text))


def table(
    titles: Sequence[str], rows: Iterable[Sequence[object]], right: Iterable[int] = ()
) -> str:
    """Aligned columns. Those whose positions are in right are aligned to the right."""
    lines = [[str(cell) for cell in row] for row in (titles, *rows)]
    widths = [max(visible_length(line[i]) for line in lines) for i in range(len(titles))]
    right = set(right)

    def pad(cell: str, i: int) -> str:
        spaces = " " * (widths[i] - visible_length(cell))
        return spaces + cell if i in right else cell + spaces

    return "\n".join(
        "  ".join(pad(cell, i) for i, cell in enumerate(line)).rstrip() for line in lines
    )


def show_value(value: Value) -> str:
    return "nothing" if value is None else repr(value)


def show_record(record: Record) -> str:
    """The notation of the textbooks: <T1, A, old value, new value>."""
    match record:
        case Start(name):
            return f"<{name} start>"
        case Update(name, key, old, new):
            return f"<{name}, {key}, {show_value(old)}, {show_value(new)}>"
        case Compensation(name, key, new, undoes):
            return f"<{name}, {key}, {show_value(new)}, undoes {undoes}>"
        case Commit(name):
            return f"<{name} commit>"
        case Abort(name):
            return f"<{name} abort>"
        case CheckpointStart(active):
            names = ", ".join(active) if active else "nobody"
            return f"<checkpoint start, active: {names}>"
        case CheckpointEnd(start):
            return f"<checkpoint end, of {start}>"


def show_log(engine: Engine, paint: Painter) -> str:
    disk = engine.disk
    rows = []
    for entry in read_entries(disk.log, 0):
        safe = entry.end <= len(disk.safe_log)
        mark = "safe" if safe else paint("only in memory", "yellow")
        checkpoint = entry.position == disk.checkpoint
        note = paint("the last checkpoint", "cyan") if checkpoint else ""
        rows.append([entry.position, show_record(entry.record), mark, note])
    if not rows:
        return "The log is empty."
    return table(["position", "record", "", ""], rows, right=[0])


def show_data(engine: Engine, keys: Iterable[str], paint: Painter) -> str:
    """Each key in memory and on the disk, where a block may still be on its way."""
    disk, rows = engine.disk, []
    for key in keys:
        frame = engine.buffer.get(key)
        memory = "-" if frame is None else show_value(frame.value)
        safe = show_block(disk.safe_blocks.get(key))
        moving = show_block(disk.moving_blocks[key]) if key in disk.moving_blocks else "-"
        rows.append(
            [key, paint(memory, "yellow") if frame and frame.changed else memory, moving, safe]
        )
    return table(["key", "in memory", "on its way", "on the disk"], rows)


def show_block(block: bytes | None) -> str:
    return "nothing" if block is None or block == b"null" else block.decode().replace('"', "'")


def show_locks(locks: LockManager) -> str:
    """One line for all the locks: A: T1 S, T2 S, then T3 X."""
    parts = []
    for key, lock in sorted(locks.locks.items()):
        holders = ", ".join(f"{name} {mode}" for name, mode in lock.holders.items())
        queue = "".join(f", then {other.transaction} {other.mode}" for other in lock.queue)
        parts.append(f"{key}: {holders}{queue}")
    return "; ".join(parts) if parts else "none"
