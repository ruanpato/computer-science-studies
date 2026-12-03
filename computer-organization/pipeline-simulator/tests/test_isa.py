"""Decoding, the text of the instructions, and what the execute stage computes."""

import random
import unittest

from encoder import BRANCHES, IMMEDIATES, LOADS, REGISTERS, SHIFTS, STORES, encode

from pipesim.isa import OPERATIONS, alu, decode, disassemble, next_pc, taken


class Decoding(unittest.TestCase):
    def test_every_operation_survives_encoding_and_decoding(self):
        """Encoding random operands and decoding the word gives the same operands."""
        pick = random.Random(1)
        seen = set()
        for _ in range(200):
            rd, rs1, rs2 = (pick.randrange(32) for _ in range(3))
            imm = pick.randint(-2048, 2047)
            far = 2 * pick.randint(-2048, 2047)
            stored = {"rd": 0, "rs1": rs1, "rs2": rs2}
            cases = [(op, (rd, rs1, rs2), {"rd": rd, "rs1": rs1, "rs2": rs2}) for op in REGISTERS]
            cases += [(op, (rd, rs1, imm), {"rd": rd, "rs1": rs1, "imm": imm}) for op in IMMEDIATES]
            cases += [(op, (rd, rs1, rs2), {"rd": rd, "rs1": rs1, "imm": rs2}) for op in SHIFTS]
            cases += [(op, (rd, imm, rs1), {"rd": rd, "rs1": rs1, "imm": imm}) for op in LOADS]
            cases += [(op, (rs2, imm, rs1), {**stored, "imm": imm}) for op in STORES]
            cases += [(op, (rs1, rs2, far), {**stored, "imm": far}) for op in BRANCHES]
            jump = 2 * pick.randint(-(1 << 19), (1 << 19) - 1)
            upper = pick.randrange(1 << 20)
            cases += [
                ("jal", (rd, jump), {"rd": rd, "imm": jump}),
                ("jalr", (rd, imm, rs1), {"rd": rd, "rs1": rs1, "imm": imm}),
                ("lui", (rd, upper), {"rd": rd, "imm": upper << 12}),
                ("auipc", (rd, upper), {"rd": rd, "imm": upper << 12}),
                ("ecall", (), {}),
            ]
            for op, operands, fields in cases:
                instruction = decode(encode(op, *operands))
                self.assertEqual(instruction.op, op)
                for name, value in fields.items():
                    self.assertEqual(getattr(instruction, name), value, (op, operands, name))
                seen.add(op)
        self.assertEqual(seen, set(OPERATIONS))

    def test_words_outside_the_subset_are_illegal(self):
        """fence, ebreak, a compressed instruction, wrong function codes, and the words 0 and -1."""
        words = (0x0000000F, 0x00100073, 0x00004501, 0x40001033, 0x00002063, 0x02001013)
        for word in (*words, 0, 0xFFFFFFFF):
            self.assertEqual(decode(word).kind, "illegal", hex(word))

    def test_x0_is_neither_a_source_nor_a_destination(self):
        """An instruction never waits for x0, and writing it changes nothing."""
        instruction = decode(encode("add", 0, 0, 5))
        self.assertEqual((instruction.sources, instruction.destination), ((5,), 0))

    def test_text(self):
        for words, pc, text in (
            (("add", 5, 6, 7), None, "add t0, t1, t2"),
            (("addi", 2, 2, -16), None, "addi sp, sp, -16"),
            (("lw", 1, 12, 2), None, "lw ra, 12(sp)"),
            (("sb", 10, -1, 8), None, "sb a0, -1(s0)"),
            (("beq", 10, 0, -8), None, "beq a0, zero, -8"),
            (("beq", 10, 0, -8), 0x400010, "beq a0, zero, 0x00400008"),
            (("jal", 1, 32), 0x400000, "jal ra, 0x00400020"),
            (("jalr", 0, 0, 1), None, "jalr zero, 0(ra)"),
            (("lui", 5, 0x10010), None, "lui t0, 0x10010"),
            (("ecall",), None, "ecall"),
            (("srai", 5, 5, 3), None, "srai t0, t0, 3"),
        ):
            self.assertEqual(disassemble(decode(encode(*words)), pc), text)


class Executing(unittest.TestCase):
    def test_edges(self):
        """Wrapping, signs, shifts by the low five bits, and the two divisions that do not stop."""
        low, most = 0x80000000, 0x7FFFFFFF
        minus = 0xFFFFFFFF
        for op, a, b, result in (
            ("add", minus, 1, 0),
            ("sub", 0, 1, minus),
            ("sll", 1, 33, 2),
            ("sra", low, 31, minus),
            ("srl", low, 31, 1),
            ("slt", low, most, 1),
            ("sltu", low, most, 0),
            ("mulh", minus, minus, 0),
            ("mulhu", minus, minus, 0xFFFFFFFE),
            ("mulhsu", minus, minus, minus),
            ("div", -7 & minus, 2, -3 & minus),
            ("rem", -7 & minus, 2, minus),
            ("rem", 7, -2 & minus, 1),
            ("div", 7, 0, minus),
            ("divu", 7, 0, minus),
            ("rem", 7, 0, 7),
            ("remu", 7, 0, 7),
            ("div", low, minus, low),
            ("rem", low, minus, 0),
        ):
            self.assertEqual(alu(decode(encode(op, 5, 6, 7)), 0, a, b), result, (op, a, b))

    def test_where_the_program_goes_on(self):
        pc = 0x400100
        beq = decode(encode("beq", 5, 6, -16))
        self.assertEqual(next_pc(beq, pc, 3, 3), pc - 16)
        self.assertEqual(next_pc(beq, pc, 3, 4), pc + 4)
        self.assertEqual(next_pc(decode(encode("jal", 1, 64)), pc, 0, 0), pc + 64)
        # jalr clears the lowest bit of the address.
        self.assertEqual(next_pc(decode(encode("jalr", 0, 5, 6)), pc, 0x400000, 0), 0x400004)

    def test_signed_and_unsigned_branches_differ(self):
        minus = 0xFFFFFFFF
        self.assertTrue(taken("blt", minus, 1))
        self.assertFalse(taken("bltu", minus, 1))
        self.assertFalse(taken("bge", minus, 1))
        self.assertTrue(taken("bgeu", minus, 1))


if __name__ == "__main__":
    unittest.main()
