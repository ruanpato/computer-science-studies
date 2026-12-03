"""The system calls of RARS that the programs of this repository use, and their input and output.

A call takes its number from a7, its arguments from a0 to a2, and puts its result in a0; a call without
a result leaves a0 as it was.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from pipesim.isa import A0, A1, A2, A7, WORD, signed
from pipesim.memory import ProgramError

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

PRINT_INT, PRINT_STRING, READ_INT, EXIT, PRINT_CHAR, WRITE, EXIT2 = 1, 4, 5, 10, 11, 64, 93


class System:
    """The operating system as the program sees it: an input, an output and an exit status."""

    def __init__(self, stdin: str = "") -> None:
        self._input = iter(stdin.splitlines())
        self._output: list[str] = []
        self.status: int | None = None

    @property
    def output(self) -> str:
        """What the program wrote, on standard output and on standard error."""
        return "".join(self._output)

    def call(self, registers: Mapping[int, int], read_byte: Callable[[int], int]) -> int:
        """Serves one call and returns the new value of a0; `status` is set when the program ends."""
        number, a0 = registers[A7], registers[A0]
        if number == PRINT_INT:
            self._output.append(str(signed(a0)))
        elif number == PRINT_CHAR:
            self._output.append(chr(a0 & 0xFF))
        elif number == PRINT_STRING:
            text = bytearray()
            while byte := read_byte(a0 + len(text) & WORD):
                text.append(byte)
            self._output.append(text.decode("utf-8", errors="replace"))
        elif number == WRITE:
            address, length = registers[A1], registers[A2]
            if a0 not in (1, 2):
                raise ProgramError(f"a write to file {a0}; only 1 and 2, the output, exist here")
            # RARS reads one byte more than it writes, and so the data accesses here are the same.
            text = bytes(read_byte(address + i & WORD) for i in range(length + 1))
            self._output.append(text[:length].decode("utf-8", errors="replace"))
            return length
        elif number == READ_INT:
            return self._read_int()
        elif number == EXIT:
            self.status = 0
        elif number == EXIT2:
            self.status = a0 & 0xFF
        else:
            raise ProgramError(
                f"the system call {number} (in a7), which this simulator does not have; it has "
                f"{PRINT_INT}, {PRINT_STRING}, {READ_INT}, {EXIT}, {PRINT_CHAR}, {WRITE} and {EXIT2}"
            )
        return a0

    def _read_int(self) -> int:
        line = next(self._input, None)
        if line is None:
            raise ProgramError("a read of an integer after the end of the input; use --input")
        try:
            value = int(line)
        except ValueError:
            value = 1 << 32
        if not -(1 << 31) <= value < 1 << 31:
            raise ProgramError(f"a read of an integer that found {line!r} in the input")
        return value & WORD
