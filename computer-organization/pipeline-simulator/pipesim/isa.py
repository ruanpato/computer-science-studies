"""The instructions of RV32IM: decoding a 32-bit word, what each instruction computes, and its text.

Every other module works on the `Instruction` that `decode` returns, never on the bits of the word.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache

WORD = 0xFFFFFFFF

REGISTER_NAMES = (
    *("zero", "ra", "sp", "gp", "tp", "t0", "t1", "t2", "s0", "s1"),
    *("a0", "a1", "a2", "a3", "a4", "a5", "a6", "a7"),
    *("s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10", "s11"),
    *("t3", "t4", "t5", "t6"),
)

A0, A1, A2, A7 = 10, 11, 12, 17

# Operations by funct3, or by funct7 and funct3, of each major opcode.
_BRANCHES = {0: "beq", 1: "bne", 4: "blt", 5: "bge", 6: "bltu", 7: "bgeu"}
_LOADS = {0: "lb", 1: "lh", 2: "lw", 4: "lbu", 5: "lhu"}
_STORES = {0: "sb", 1: "sh", 2: "sw"}
_IMMEDIATES = {0: "addi", 2: "slti", 3: "sltiu", 4: "xori", 6: "ori", 7: "andi"}
_SHIFTS = {(0x00, 1): "slli", (0x00, 5): "srli", (0x20, 5): "srai"}
_REGISTERS = {
    (0x00, 0): "add",
    (0x20, 0): "sub",
    (0x00, 1): "sll",
    (0x00, 2): "slt",
    (0x00, 3): "sltu",
    (0x00, 4): "xor",
    (0x00, 5): "srl",
    (0x20, 5): "sra",
    (0x00, 6): "or",
    (0x00, 7): "and",
    (0x01, 0): "mul",
    (0x01, 1): "mulh",
    (0x01, 2): "mulhsu",
    (0x01, 3): "mulhu",
    (0x01, 4): "div",
    (0x01, 5): "divu",
    (0x01, 6): "rem",
    (0x01, 7): "remu",
}

ACCESS_SIZE = {"lb": 1, "lbu": 1, "sb": 1, "lh": 2, "lhu": 2, "sh": 2, "lw": 4, "sw": 4}

OPERATIONS = (
    *("lui", "auipc", "jal", "jalr", "ecall"),
    *_BRANCHES.values(),
    *_LOADS.values(),
    *_STORES.values(),
    *_IMMEDIATES.values(),
    *_SHIFTS.values(),
    *_REGISTERS.values(),
)


@dataclass(frozen=True, slots=True)
class Instruction:
    """A decoded instruction.

    `kind` says what the pipeline does with it: `alu`, `load`, `store`, `branch`, `jal`, `jalr`,
    `ecall` or `illegal`. `sources` are the registers it needs, without x0, and `destination` is the
    register it writes, 0 when it writes none.
    """

    word: int
    op: str
    kind: str
    rd: int = 0
    rs1: int = 0
    rs2: int = 0
    imm: int = 0
    sources: tuple[int, ...] = ()
    destination: int = 0

    @property
    def late(self) -> bool:
        """Whether its result exists only after the memory stage."""
        return self.kind in ("load", "ecall")

    @property
    def jumps(self) -> bool:
        """Whether the next instruction may be another one than the one after it."""
        return self.kind in ("branch", "jal", "jalr")


def signed(value: int, bits: int = 32) -> int:
    """The low `bits` bits of `value`, read in two's complement."""
    value &= (1 << bits) - 1
    return value - (1 << bits) if value >> (bits - 1) else value


def _make(word: int, op: str, kind: str, rd=0, rs1=0, rs2=0, imm=0) -> Instruction:
    sources = tuple(register for register in dict.fromkeys((rs1, rs2)) if register)
    return Instruction(word, op, kind, rd, rs1, rs2, imm, sources, rd)


@cache
def decode(word: int) -> Instruction:
    """The instruction a word encodes; its kind is `illegal` when the word is not of RV32IM."""
    opcode = word & 0x7F
    rd, rs1, rs2 = word >> 7 & 31, word >> 15 & 31, word >> 20 & 31
    funct3, funct7 = word >> 12 & 7, word >> 25
    i_imm = signed(word >> 20, 12)
    if opcode == 0x33:
        op = _REGISTERS.get((funct7, funct3))
        if op:
            return _make(word, op, "alu", rd, rs1, rs2)
    elif opcode == 0x13:
        if funct3 in (1, 5):
            op = _SHIFTS.get((funct7, funct3))
            if op:
                return _make(word, op, "alu", rd, rs1, imm=rs2)
        else:
            return _make(word, _IMMEDIATES[funct3], "alu", rd, rs1, imm=i_imm)
    elif opcode == 0x03 and funct3 in _LOADS:
        return _make(word, _LOADS[funct3], "load", rd, rs1, imm=i_imm)
    elif opcode == 0x23 and funct3 in _STORES:
        imm = signed(funct7 << 5 | rd, 12)
        return _make(word, _STORES[funct3], "store", 0, rs1, rs2, imm)
    elif opcode == 0x63 and funct3 in _BRANCHES:
        imm = (word >> 31) << 12 | (word >> 7 & 1) << 11 | (word >> 25 & 63) << 5
        imm = signed(imm | (word >> 8 & 15) << 1, 13)
        return _make(word, _BRANCHES[funct3], "branch", 0, rs1, rs2, imm)
    elif opcode == 0x6F:
        imm = (word >> 31) << 20 | (word >> 12 & 255) << 12 | (word >> 20 & 1) << 11
        imm = signed(imm | (word >> 21 & 1023) << 1, 21)
        return _make(word, "jal", "jal", rd, imm=imm)
    elif opcode == 0x67 and funct3 == 0:
        return _make(word, "jalr", "jalr", rd, rs1, imm=i_imm)
    elif opcode == 0x37:
        return _make(word, "lui", "alu", rd, imm=word & 0xFFFFF000)
    elif opcode == 0x17:
        return _make(word, "auipc", "alu", rd, imm=word & 0xFFFFF000)
    elif word == 0x73:
        # A system call takes its number from a7 and up to three arguments from a0 to a2, and its
        # result goes to a0.
        return Instruction(word, "ecall", "ecall", sources=(A7, A0, A1, A2), destination=A0)
    return Instruction(word, "illegal", "illegal")


def _divide(a: int, b: int) -> int:
    """The quotient of two signed numbers, rounded towards zero."""
    quotient = abs(a) // abs(b)
    return -quotient if (a < 0) != (b < 0) else quotient


def alu(instruction: Instruction, pc: int, a: int, b: int) -> int:
    """What the execute stage computes, modulo 2^32, from the values of rs1 and rs2.

    For an arithmetic instruction it is the result, for a load or a store the address, and for a
    jump the return address, pc + 4.
    """
    return _alu(instruction, pc, a, b) & WORD


def _alu(instruction: Instruction, pc: int, a: int, b: int) -> int:
    op, imm = instruction.op, instruction.imm
    kind = instruction.kind
    if kind in ("load", "store"):
        return a + imm
    if kind in ("jal", "jalr"):
        return pc + 4
    match op:
        case "addi":
            return a + imm
        case "add":
            return a + b
        case "sub":
            return a - b
        case "lui":
            return imm
        case "auipc":
            return pc + imm
        case "slli":
            return a << imm
        case "srli":
            return a >> imm
        case "srai":
            return signed(a) >> imm
        case "andi":
            return a & imm
        case "ori":
            return a | imm
        case "xori":
            return a ^ imm
        case "slti":
            return signed(a) < imm
        case "sltiu":
            return a < (imm & WORD)
        case "and":
            return a & b
        case "or":
            return a | b
        case "xor":
            return a ^ b
        case "sll":
            return a << (b & 31)
        case "srl":
            return a >> (b & 31)
        case "sra":
            return signed(a) >> (b & 31)
        case "slt":
            return signed(a) < signed(b)
        case "sltu":
            return a < b
        case "mul":
            return a * b
        case "mulh":
            return signed(a) * signed(b) >> 32
        case "mulhsu":
            return signed(a) * b >> 32
        case "mulhu":
            return a * b >> 32
        # A division by zero does not stop the program: the quotient is all ones and the remainder
        # is the dividend.
        case "div":
            return _divide(signed(a), signed(b)) if b else WORD
        case "divu":
            return a // b if b else WORD
        case "rem":
            return signed(a) - _divide(signed(a), signed(b)) * signed(b) if b else a
        case "remu":
            return a % b if b else a
    return 0


def taken(op: str, a: int, b: int) -> bool:
    """Whether a conditional branch is taken, for the values of rs1 and rs2."""
    match op:
        case "beq":
            return a == b
        case "bne":
            return a != b
        case "blt":
            return signed(a) < signed(b)
        case "bge":
            return signed(a) >= signed(b)
        case "bltu":
            return a < b
        case "bgeu":
            return a >= b
    raise ValueError(f"{op} is not a conditional branch")


def next_pc(instruction: Instruction, pc: int, a: int, b: int) -> int:
    """The address of the instruction that runs after this one."""
    if instruction.kind == "branch" and taken(instruction.op, a, b):
        return pc + instruction.imm & WORD
    if instruction.kind == "jal":
        return pc + instruction.imm & WORD
    if instruction.kind == "jalr":
        return a + instruction.imm & WORD & ~1
    return pc + 4 & WORD


def load_value(op: str, data: bytes) -> int:
    """The 32-bit value that a load puts in its register, from the bytes it read."""
    value = int.from_bytes(data, "little")
    if op in ("lb", "lh"):
        value = signed(value, 8 * len(data)) & WORD
    return value


def disassemble(instruction: Instruction, pc: int | None = None) -> str:
    """The text of an instruction; with its address, jumps and branches show where they go."""
    op, kind, imm = instruction.op, instruction.kind, instruction.imm
    rd, rs1, rs2 = (
        REGISTER_NAMES[number] for number in (instruction.rd, instruction.rs1, instruction.rs2)
    )
    target = f"{imm:+d}" if pc is None else f"0x{pc + imm & WORD:08x}"
    if kind == "illegal":
        # The word 0 stands for an address outside the program.
        return f"illegal 0x{instruction.word:08x}" if instruction.word else "(no instruction)"
    if kind == "ecall":
        return "ecall"
    if kind == "load" or kind == "jalr":
        return f"{op} {rd}, {imm}({rs1})"
    if kind == "store":
        return f"{op} {rs2}, {imm}({rs1})"
    if kind == "branch":
        return f"{op} {rs1}, {rs2}, {target}"
    if kind == "jal":
        return f"{op} {rd}, {target}"
    if op in ("lui", "auipc"):
        return f"{op} {rd}, 0x{imm >> 12:x}"
    if instruction.word & 0x7F == 0x33:
        return f"{op} {rd}, {rs1}, {rs2}"
    return f"{op} {rd}, {rs1}, {imm}"
