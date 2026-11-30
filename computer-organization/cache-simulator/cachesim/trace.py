"""Memory-access traces: one access per line, as rars-trace of the riscv image writes them.

    <kind> <address> [<size>]   # comment

The kind is I (instruction fetch), R (data read) or W (data write), in upper or lower case. The
address is hexadecimal with 0x, or decimal. The size is in bytes and is 4 by default. Everything
after # is a comment, and blank lines are skipped.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable
    from typing import TextIO


class TraceError(ValueError):
    """A trace line that cannot be read."""


@dataclass(frozen=True)
class TraceEntry:
    kind: str
    address: int
    size: int = 4
    line: int = 0


def parse_line(text: str, line_number: int = 0) -> TraceEntry | None:
    """The access on one line of a trace, or None for a blank line or a comment."""
    fields = text.split("#", 1)[0].split()
    if not fields:
        return None
    where = f"line {line_number}: " if line_number else ""
    if len(fields) not in (2, 3):
        raise TraceError(
            f"{where}expected '<kind> <address> [<size>]', such as 'R 0x10010000 4', "
            f"but found {len(fields)} fields"
        )
    kind = fields[0].upper()
    if kind not in ("I", "R", "W"):
        raise TraceError(f"{where}unknown access kind {fields[0]!r}; use I, R or W")
    try:
        address = int(fields[1], 0)
    except ValueError:
        raise TraceError(
            f"{where}cannot read the address {fields[1]!r}; write it as 0x1000 or 4096"
        ) from None
    size = 4
    if len(fields) == 3:
        try:
            size = int(fields[2], 0)
        except ValueError:
            size = 0
        if size < 1:
            raise TraceError(f"{where}the size {fields[2]!r} must be a positive number of bytes")
    if address < 0:
        raise TraceError(f"{where}the address {fields[1]!r} is negative")
    return TraceEntry(kind, address, size, line_number)


def parse_trace(lines: Iterable[str]) -> list[TraceEntry]:
    entries = []
    for number, text in enumerate(lines, start=1):
        entry = parse_line(text, number)
        if entry is not None:
            entries.append(entry)
    return entries


def read_trace(path: str) -> list[TraceEntry]:
    """The accesses of the trace file at `path`; '-' reads standard input."""
    if path == "-":
        return parse_trace(sys.stdin)
    with open(path, encoding="utf-8") as file:
        try:
            return parse_trace(file)
        except TraceError as error:
            raise TraceError(f"{path}, {error}") from None


def write_trace(entries: Iterable[TraceEntry], file: TextIO) -> None:
    """Writes accesses in the format that read_trace reads."""
    file.writelines(f"{entry.kind} 0x{entry.address:08x} {entry.size}\n" for entry in entries)
