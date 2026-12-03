"""A small assembler for the tests: instructions as tuples, with labels, turned into an image.

    assemble([("addi", 5, 0, 4), "loop", ("addi", 5, 5, -1), ("bne", 5, 0, "loop")])

The operands come in the order of the assembly: destination first; for a load, the register, the
offset and the base; for a store, the register to write, the offset and the base.
"""

from __future__ import annotations

from pipesim.image import TEXT_START, Image
from pipesim.isa import _BRANCHES, _IMMEDIATES, _LOADS, _REGISTERS, _SHIFTS, _STORES

BRANCHES = {op: code for code, op in _BRANCHES.items()}
LOADS = {op: code for code, op in _LOADS.items()}
STORES = {op: code for code, op in _STORES.items()}
IMMEDIATES = {op: code for code, op in _IMMEDIATES.items()}
SHIFTS = {op: code for code, op in _SHIFTS.items()}
REGISTERS = {op: code for code, op in _REGISTERS.items()}
EXIT = [("addi", 17, 0, 10), ("ecall",)]


def encode(op: str, *operands: int) -> int:
    """The word of one instruction; branches and jumps take the distance to their target."""
    if op == "ecall":
        return 0x73
    if op in REGISTERS:
        rd, rs1, rs2 = operands
        funct7, funct3 = REGISTERS[op]
        return funct7 << 25 | rs2 << 20 | rs1 << 15 | funct3 << 12 | rd << 7 | 0x33
    if op in SHIFTS:
        rd, rs1, shift = operands
        funct7, funct3 = SHIFTS[op]
        return funct7 << 25 | shift << 20 | rs1 << 15 | funct3 << 12 | rd << 7 | 0x13
    if op in IMMEDIATES:
        rd, rs1, imm = operands
        return (imm & 0xFFF) << 20 | rs1 << 15 | IMMEDIATES[op] << 12 | rd << 7 | 0x13
    if op in LOADS:
        rd, imm, rs1 = operands
        return (imm & 0xFFF) << 20 | rs1 << 15 | LOADS[op] << 12 | rd << 7 | 0x03
    if op == "jalr":
        rd, imm, rs1 = operands
        return (imm & 0xFFF) << 20 | rs1 << 15 | rd << 7 | 0x67
    if op in STORES:
        rs2, imm, rs1 = operands
        low, high = imm & 31, imm >> 5 & 127
        return high << 25 | rs2 << 20 | rs1 << 15 | STORES[op] << 12 | low << 7 | 0x23
    if op in BRANCHES:
        rs1, rs2, imm = operands
        high = (imm >> 12 & 1) << 6 | imm >> 5 & 63
        low = (imm >> 1 & 15) << 1 | imm >> 11 & 1
        return high << 25 | rs2 << 20 | rs1 << 15 | BRANCHES[op] << 12 | low << 7 | 0x63
    if op == "jal":
        rd, imm = operands
        field = (imm >> 20 & 1) << 19 | (imm >> 1 & 1023) << 9 | (imm >> 11 & 1) << 8
        return (field | imm >> 12 & 255) << 12 | rd << 7 | 0x6F
    if op in ("lui", "auipc"):
        rd, imm = operands
        return (imm & 0xFFFFF) << 12 | rd << 7 | (0x37 if op == "lui" else 0x17)
    raise ValueError(f"no encoding for {op}")


def assemble(program: list, data: dict[int, int] | None = None, name: str = "test") -> Image:
    """An image of tuples and labels; a tuple ("word", n) gives a word as it is."""
    labels, place = {}, 0
    for item in program:
        if isinstance(item, str):
            labels[item] = place
        else:
            place += 4
    text: list[int] = []
    for item in program:
        if isinstance(item, str):
            continue
        op, *operands = item
        here = 4 * len(text)
        values = [labels[v] - here if isinstance(v, str) else v for v in operands]
        text.append(values[0] if op == "word" else encode(op, *values))
    assert len(text) * 4 == place and TEXT_START % 4 == 0
    return Image(name, text, data or {})
