"""A plain interpreter of the same programs: one instruction at a time, with no pipeline.

It says what the architecture asks for: the final registers, memory and output of a program on the
pipeline must be the ones it finds. It keeps no time.
"""

from __future__ import annotations

from collections.abc import Callable

from pipesim.image import TEXT_START, Image
from pipesim.isa import (
    ACCESS_SIZE,
    WORD,
    Instruction,
    alu,
    decode,
    disassemble,
    load_value,
    next_pc,
)
from pipesim.memory import MemorySystem, ProgramError
from pipesim.system import System

ILLEGAL = "not an instruction of RV32IM"
LEFT = "the program left its instructions"
MAX_INSTRUCTIONS = 5_000_000
STACK_TOP = 0x7FFFEFFC
GLOBAL_POINTER = 0x10008000


def initial_registers() -> list[int]:
    """The registers as RARS sets them before the first instruction."""
    registers = [0] * 32
    registers[2], registers[3] = STACK_TOP, GLOBAL_POINTER
    return registers


class Sequential:
    """Runs a program to its end, or to the first thing it does wrong."""

    def __init__(self, image: Image, stdin: str = "") -> None:
        self.memory = MemorySystem(image)
        self.system = System(stdin)
        self.registers = initial_registers()
        self.pc = TEXT_START
        self.retired = 0

    def run(
        self,
        max_instructions: int = MAX_INSTRUCTIONS,
        on_instruction: Callable[[int, Instruction, int], None] | None = None,
    ) -> int:
        """Returns the exit status. `on_instruction` hears the address, the instruction and the
        address of the next one, for each instruction that runs."""
        while self.system.status is None:
            if self.retired >= max_instructions:
                raise ProgramError(f"more than {max_instructions} instructions; it may never end")
            pc = self.pc
            instruction = self.step()
            if on_instruction is not None:
                on_instruction(pc, instruction, self.pc)
        return self.system.status

    def step(self) -> Instruction:
        pc, registers = self.pc, self.registers
        word, _ = self.memory.fetch(pc)
        if word is None:
            word = 0
        instruction = decode(word)
        a, b = registers[instruction.rs1], registers[instruction.rs2]
        try:
            value = self._execute(instruction, pc, a, b)
        except ProgramError as error:
            raise ProgramError(f"at 0x{pc:08x}, {disassemble(instruction, pc)}: {error}") from None
        if instruction.destination:
            registers[instruction.destination] = value
        self.pc = next_pc(instruction, pc, a, b)
        self.retired += 1
        return instruction

    def _execute(self, instruction: Instruction, pc: int, a: int, b: int) -> int:
        kind, op = instruction.kind, instruction.op
        if kind == "illegal":
            raise ProgramError(ILLEGAL if instruction.word else LEFT)
        if kind == "ecall":
            return self.system.call(
                dict(enumerate(self.registers)), lambda address: self.memory.read(address, 1)[0][0]
            )
        value = alu(instruction, pc, a, b)
        if kind == "load":
            return load_value(op, self.memory.read(value, ACCESS_SIZE[op])[0])
        if kind == "store":
            size = ACCESS_SIZE[op]
            self.memory.write(value, (b & WORD >> 32 - 8 * size).to_bytes(size, "little"))
        return value
