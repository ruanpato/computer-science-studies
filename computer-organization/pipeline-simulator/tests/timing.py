"""A second way to count the cycles of a run, from formulas instead of a pipeline.

It takes the instructions in the order the plain interpreter runs them and computes, for each one, the
last cycle it spends in decode. With d(i) for that cycle:

- the first instruction is in decode in cycle 2, and the next is there at least one cycle later;
- one cycle is lost after a `jal` and after a branch guessed taken and taken, and two after a `jalr` and
  after a branch guessed wrong;
- with forwarding, an instruction that needs the result of a load or of a system call is in decode at
  least two cycles after it; without forwarding, three cycles after whatever wrote the register;
- the last instruction writes back three cycles after it leaves decode.

There are no caches and no branch target buffer here.
"""

from __future__ import annotations

from pipesim.image import Image
from pipesim.isa import Instruction
from pipesim.predictors import Predictor
from pipesim.sequential import Sequential


def count_cycles(image: Image, stdin: str, predictor: Predictor, forwarding: bool) -> int:
    decode_cycle, gap = 1, 1
    written: dict[int, tuple[int, bool]] = {}  # register: last decode cycle of its writer, and late

    def on_instruction(pc: int, instruction: Instruction, following: int) -> None:
        nonlocal decode_cycle, gap
        cycle = decode_cycle + gap
        for register in instruction.sources:
            when, late = written.get(register, (-9, False))
            if not forwarding:
                cycle = max(cycle, when + 3)
            elif late:
                cycle = max(cycle, when + 2)
        decode_cycle, gap = cycle, 1
        if instruction.destination:
            written[instruction.destination] = (cycle, instruction.late)
        if instruction.kind == "jal":
            gap = 2
        elif instruction.kind == "jalr":
            gap = 3
        elif instruction.kind == "branch":
            taken = following != pc + 4
            guess = predictor.predict(pc, pc + instruction.imm)
            predictor.update(pc, taken)
            gap = 3 if guess != taken else 2 if taken else 1

    Sequential(image, stdin).run(on_instruction=on_instruction)
    return decode_cycle + 3
