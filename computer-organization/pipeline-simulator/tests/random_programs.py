"""Short random programs that always end: arithmetic, loads and stores, branches, loops and calls.

They use few registers and few addresses, so that an instruction often needs the result of the one before
it. Loops count down in registers that nothing else writes, branches and jumps only go forward, and
functions call nothing.
"""

from __future__ import annotations

import random

from encoder import BRANCHES, EXIT, IMMEDIATES, REGISTERS, SHIFTS, assemble

POOL = (5, 6, 7, 10, 11, 12)
BASE, COUNTERS = 8, (18, 19)
DATA = 0x10010000


class Writer:
    def __init__(self, seed: int) -> None:
        self.random = random.Random(seed)
        self.items: list = []
        self.labels = 0
        self.functions: list[str] = []

    def label(self, stem: str) -> str:
        self.labels += 1
        return f"{stem}{self.labels}"

    def straight(self) -> tuple:
        """One instruction that neither branches nor jumps."""
        pick, pool = self.random.choice, (*POOL, 0)
        kind = self.random.random()
        if kind < 0.35:
            return pick(tuple(REGISTERS)), pick(pool), pick(pool), pick(pool)
        if kind < 0.55:
            constant = self.random.randint(-2048, 2047)
            return pick(tuple(IMMEDIATES)), pick(pool), pick(pool), constant
        if kind < 0.6:
            return pick(tuple(SHIFTS)), pick(pool), pick(pool), self.random.randrange(32)
        if kind < 0.65:
            return pick(("lui", "auipc")), pick(pool), self.random.randrange(1 << 20)
        op, size = pick((("w", 4), ("w", 4), ("h", 2), ("b", 1)))
        offset = self.random.randrange(0, 64, size)
        if kind < 0.85:
            suffix = pick(("", "u")) if size < 4 else ""
            return f"l{op}{suffix}", pick(pool), offset, BASE
        return f"s{op}", pick(pool), offset, BASE

    def block(self, length: int, depth: int = 0, calls: bool = True) -> None:
        for _ in range(length):
            kind = self.random.random()
            if kind < 0.70:
                self.items.append(self.straight())
            elif kind < 0.85:
                self.skip(calls)
            elif kind < 0.92 and depth < len(COUNTERS):
                self.loop(depth, calls)
            elif kind < 0.96 and calls:
                self.items.append(("jal", 1, self.function()))
            else:
                self.print_one()

    def skip(self, calls: bool) -> None:
        """A branch or a jump over a few instructions."""
        over = self.label("over")
        if self.random.random() < 0.8:
            a, b = self.random.choice(POOL), self.random.choice((*POOL, 0))
            self.items.append((self.random.choice(tuple(BRANCHES)), a, b, over))
        else:
            self.items.append(("jal", 0, over))
        self.block(self.random.randint(1, 3), len(COUNTERS), calls)
        self.items.append(over)

    def loop(self, depth: int, calls: bool) -> None:
        counter, again = COUNTERS[depth], self.label("again")
        self.items.append(("addi", counter, 0, self.random.randint(1, 5)))
        self.items.append(again)
        self.block(self.random.randint(1, 5), depth + 1, calls)
        self.items += [("addi", counter, counter, -1), ("bne", counter, 0, again)]

    def function(self) -> str:
        if len(self.functions) < 2:
            self.functions.append(self.label("function"))
        return self.random.choice(self.functions)

    def print_one(self) -> None:
        """Prints a0 as an integer and uses a0 right after."""
        self.items += [("addi", 17, 0, 1), ("ecall",), ("add", 5, 10, 10)]


def random_program(seed: int, length: int = 25):
    writer = Writer(seed)
    pick = writer.random
    writer.items = [("lui", BASE, DATA >> 12)]
    writer.items += [("addi", register, 0, pick.randint(-9, 9)) for register in POOL]
    writer.block(length)
    writer.items += EXIT
    for name in writer.functions:
        writer.items.append(name)
        writer.block(pick.randint(1, 6), len(COUNTERS), calls=False)
        writer.items.append(("jalr", 0, 0, 1))
    data = {DATA + 4 * i: pick.getrandbits(32) for i in range(16)}
    return assemble(writer.items, data, f"random-{seed}")
