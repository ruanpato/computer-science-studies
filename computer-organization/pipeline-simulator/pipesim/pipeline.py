"""The five-stage pipeline: fetch, decode, execute, memory and write-back, one cycle at a time.

Each cycle works from the last stage to the first, so that an instruction sees what the older ones did
in the same cycle:

- write-back writes the register file in the first half of the cycle, and decode reads it in the
  second half, so decode sees the value that write-back is writing;
- conditional branches and `jalr` are decided in execute, two cycles after they were fetched; `jal` goes
  where it points from decode, and so does a branch that the predictor takes for taken;
- decode holds an instruction whose operand does not exist yet, and the stages after it go on;
- memory holds every stage before it while the data cache brings a block.

A slot that brings no instruction to write-back is a bubble, and every bubble carries what caused it.
So the cycles of a run are always the instructions, the four cycles that fill the pipeline, and the
bubbles of each cause.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from pipesim.image import TEXT_START
from pipesim.isa import (
    ACCESS_SIZE,
    REGISTER_NAMES,
    WORD,
    Instruction,
    alu,
    decode,
    disassemble,
    load_value,
    next_pc,
    taken,
)
from pipesim.memory import MemorySystem, ProgramError
from pipesim.predictors import Predictor, TargetBuffer
from pipesim.sequential import ILLEGAL, LEFT, initial_registers
from pipesim.system import System

STAGES = ("IF", "ID", "EX", "ME", "WB")
MAX_CYCLES = 10_000_000

FILL = "filling the pipeline"
END = "the program ended"
DATA = "data hazards"
BRANCH = "branches"
JUMP = "jumps"
FETCH_MISS = "instruction cache misses"
DATA_MISS = "data cache misses"
CAUSES = (DATA, BRANCH, JUMP, FETCH_MISS, DATA_MISS)


class Slot:
    """What a stage holds in a cycle: an instruction on its way, or a bubble with its cause."""

    __slots__ = (
        *("instruction", "cause", "pc", "number", "started", "wait"),
        *("predicted_pc", "guess", "operands", "a", "b", "result", "value", "exits"),
    )

    def __init__(self, cause: str | None = None, pc: int = 0, number: int = 0) -> None:
        self.cause = cause
        self.instruction: Instruction | None = None
        self.pc = pc
        self.number = number  # the order of the fetch, from 1
        self.started = False  # whether this stage already did its work on it
        self.wait = 0  # cycles it still has to wait in this stage
        self.predicted_pc = pc + 4 & WORD  # where the fetch went on after it
        self.guess: bool | None = None  # what the predictor said about a branch
        self.operands: dict[int, int] = {}
        self.a = self.b = 0
        self.result = 0  # what execute computed: a value, an address or a return address
        self.value = 0  # what write-back puts in the register
        self.exits = False

    def __bool__(self) -> bool:
        return self.instruction is not None


@dataclass
class Stats:
    """The counts of a run."""

    cycles: int = 0
    instructions: int = 0
    fill: int = 0
    bubbles: dict[str, int] = field(default_factory=lambda: dict.fromkeys(CAUSES, 0))
    branches: int = 0
    branches_taken: int = 0
    mispredicted: int = 0
    jumps: int = 0
    flushes: int = 0
    flushed: int = 0

    @property
    def stalls(self) -> int:
        """The cycles in which a stage waited: for an operand or for a cache."""
        return sum(self.bubbles[cause] for cause in (DATA, FETCH_MISS, DATA_MISS))

    @property
    def cpi(self) -> float:
        return self.cycles / self.instructions if self.instructions else 0.0

    @property
    def accuracy(self) -> float | None:
        """The share of the conditional branches whose direction was guessed; None without any."""
        return 1 - self.mispredicted / self.branches if self.branches else None


class Pipeline:
    """Runs a program, one call of `cycle` per clock cycle.

    `forwarding` sends a result to execute straight from the pipeline registers EX/MEM and MEM/WB; without
    it, an instruction waits in decode until its operands are in the register file. After each cycle,
    `shown` holds the five slots that were in the stages during it, and `events` says what happened.
    """

    def __init__(
        self,
        memory: MemorySystem,
        system: System | None = None,
        predictor: Predictor | None = None,
        targets: TargetBuffer | None = None,
        forwarding: bool = True,
    ) -> None:
        self.memory = memory
        self.system = system or System()
        self.predictor = predictor or Predictor()
        self.targets = targets or TargetBuffer(0)
        self.forwarding = forwarding
        self.registers = initial_registers()
        self.stats = Stats()
        self.finished = False
        self.narrate = False
        self.events: list[str] = []
        self._fetched = 0
        self.fe = self._new_fetch(TEXT_START)
        self.de, self.ex, self.me, self.wb = (Slot(FILL) for _ in range(4))
        self.shown: tuple[Slot, ...] = (self.fe, self.de, self.ex, self.me, self.wb)

    def run(
        self,
        max_cycles: int = MAX_CYCLES,
        on_cycle: Callable[[Pipeline], None] | None = None,
    ) -> int:
        """Runs the program to its end and returns its exit status."""
        while not self.finished:
            if self.stats.cycles >= max_cycles:
                raise ProgramError(f"more than {max_cycles} cycles; it may never end")
            self.cycle()
            if on_cycle is not None:
                on_cycle(self)
        self.memory.settle()
        return self.system.status or 0

    # ------------------------------------------------------------ one cycle

    def cycle(self) -> None:
        self.stats.cycles += 1
        self.events = []
        self.shown = (self.fe, self.de, self.ex, self.me, self.wb)
        self._write_back()
        if self.finished:
            return
        self._access_memory()
        redirect = self._execute()
        self._fetch()
        if self.me.wait:
            self._hold_for_memory()
            return
        self.wb = self.me
        self.me = self.ex
        self.me.started = False
        if self.wb.exits:
            # Nothing after the end of the program may go on, not even a branch in execute.
            self.fe = self.de = self.ex = self.me = Slot(END)
            return
        if redirect is not None:
            self._redirect_from_execute(redirect)
            return
        if self._must_wait():
            self.ex = Slot(DATA)
            self.fe.wait = max(0, self.fe.wait - 1)
            return
        target = self._leave_decode()
        self.ex, cause = self.de, None
        self.ex.started = False
        if target is not None:
            cause = JUMP if self.de.instruction.kind == "jal" else BRANCH
            self._flush([self.fe], self.de, target)
            self.de = Slot(cause)
            self.fe = self._new_fetch(target)
        elif self.fe.wait:
            self.fe.wait -= 1
            self.de = Slot(FETCH_MISS)
        else:
            self._predict_in_fetch(self.fe)
            self.de = self.fe
            self.de.started = False
            self.fe = self._new_fetch(self.de.predicted_pc)

    def _hold_for_memory(self) -> None:
        """The data cache is bringing a block: everything before write-back stays where it is."""
        self.me.wait -= 1
        self.wb = Slot(DATA_MISS)
        self.fe.wait = max(0, self.fe.wait - 1)

    def _redirect_from_execute(self, target: int) -> None:
        """The fetch followed the wrong path: what it brought becomes bubbles."""
        branch = self.ex
        cause = BRANCH if branch.instruction.kind == "branch" else JUMP
        self._flush([self.de, self.fe], branch, target)
        self.ex = self.de if not self.de else Slot(cause)
        self.de = Slot(cause)
        self.fe = self._new_fetch(target)

    def _flush(self, slots: list[Slot], by: Slot, target: int) -> None:
        thrown = [slot for slot in slots if slot]
        self.stats.flushes += 1
        self.stats.flushed += len(thrown)
        if self.narrate:
            names = ", ".join(f"#{slot.number}" for slot in thrown) or "nothing"
            self.events.append(
                f"#{by.number} sends the fetch to 0x{target:08x}; thrown away: {names}"
            )

    # ------------------------------------------------------------ stages

    def _write_back(self) -> None:
        slot = self.wb
        if not slot:
            if slot.cause == FILL:
                self.stats.fill += 1
            else:
                self.stats.bubbles[slot.cause] += 1
            return
        self.stats.instructions += 1
        if slot.instruction.destination:
            self.registers[slot.instruction.destination] = slot.value
        self.finished = slot.exits

    def _access_memory(self) -> None:
        slot = self.me
        if not slot or slot.started:
            return
        slot.started = True
        slot.value = slot.result
        instruction = slot.instruction
        kind, op = instruction.kind, instruction.op
        try:
            if kind == "illegal":
                raise ProgramError(ILLEGAL if instruction.word else LEFT)
            if kind == "load":
                data, slot.wait = self.memory.read(slot.result, ACCESS_SIZE[op])
                slot.value = load_value(op, data)
            elif kind == "store":
                size = ACCESS_SIZE[op]
                data = (slot.b & WORD >> 32 - 8 * size).to_bytes(size, "little")
                slot.wait = self.memory.write(slot.result, data)
            elif kind == "ecall":
                slot.value = self.system.call(slot.operands, lambda a: self._read_byte(slot, a))
                slot.exits = self.system.status is not None
        except ProgramError as error:
            raise ProgramError(
                f"at 0x{slot.pc:08x}, {disassemble(instruction, slot.pc)}: {error}"
            ) from None
        if slot.wait and self.narrate:
            self.events.append(f"#{slot.number} misses in the data cache: {slot.wait} cycles")

    def _read_byte(self, slot: Slot, address: int) -> int:
        data, wait = self.memory.read(address, 1)
        slot.wait += wait
        return data[0]

    def _execute(self) -> int | None:
        """Computes, and returns where the fetch must go when it went the wrong way."""
        slot = self.ex
        if not slot or self.me.exits:
            return None
        instruction = slot.instruction
        if not slot.started:
            slot.started = True
            if self.forwarding:
                self._forward(slot)
            slot.a = slot.operands.get(instruction.rs1, 0)
            slot.b = slot.operands.get(instruction.rs2, 0)
            slot.result = alu(instruction, slot.pc, slot.a, slot.b)
        if not instruction.jumps or self.me.wait:
            return None
        actual = next_pc(instruction, slot.pc, slot.a, slot.b)
        if instruction.kind == "branch":
            self._learn(slot, taken(instruction.op, slot.a, slot.b))
        else:
            self.stats.jumps += 1
        if actual != slot.pc + 4:
            self.targets.update(slot.pc, actual, instruction.kind == "branch")
        return actual if actual != slot.predicted_pc else None

    def _learn(self, slot: Slot, outcome: bool) -> None:
        stats = self.stats
        stats.branches += 1
        stats.branches_taken += outcome
        stats.mispredicted += outcome != slot.guess
        self.predictor.update(slot.pc, outcome)
        if self.narrate:
            right = "as guessed" if outcome == slot.guess else "not as guessed"
            self.events.append(f"#{slot.number} is {'taken' if outcome else 'not taken'}, {right}")

    def _forward(self, slot: Slot) -> None:
        """Replaces operands by the results that have not reached the register file yet."""
        for register in slot.operands:
            for stage, source in (("EX/MEM", self.me), ("MEM/WB", self.wb)):
                if source and source.instruction.destination == register:
                    slot.operands[register] = source.result if source is self.me else source.value
                    if self.narrate:
                        self.events.append(
                            f"#{slot.number} takes {REGISTER_NAMES[register]} from {stage}, "
                            f"the result of #{source.number}"
                        )
                    break

    def _must_wait(self) -> bool:
        """Whether decode holds its instruction because an operand does not exist yet.

        It runs when the older instructions moved on: `me` is the one that was in execute during this
        cycle, and `wb` the one that was in memory.
        """
        if not self.de:
            return False
        sources = self.de.instruction.sources
        for older in (self.me, self.wb):
            if not older or older.instruction.destination not in sources:
                continue
            if self.forwarding and not (older is self.me and older.instruction.late):
                continue
            if self.narrate:
                name = REGISTER_NAMES[older.instruction.destination]
                self.events.append(
                    f"#{self.de.number} waits in decode for {name}, the result of #{older.number}"
                )
            return True
        return False

    def _leave_decode(self) -> int | None:
        """Reads the registers, and returns the target when decode sends the fetch elsewhere."""
        slot = self.de
        if not slot:
            return None
        instruction = slot.instruction
        slot.operands = {register: self.registers[register] for register in instruction.sources}
        target = slot.pc + instruction.imm & WORD
        if instruction.kind == "branch" and slot.guess is None:
            slot.guess = self.predictor.predict(slot.pc, target)
            if slot.guess:
                slot.predicted_pc = target
                return target
        elif instruction.kind == "jal" and slot.predicted_pc != target:
            slot.predicted_pc = target
            return target
        return None

    def _fetch(self) -> None:
        slot = self.fe
        if slot.started:
            return
        slot.started = True
        word, slot.wait = self.memory.fetch(slot.pc)
        # The word 0, which no instruction has, stands for an address with no instruction.
        slot.instruction = decode(word or 0)
        if slot.wait and self.narrate:
            self.events.append(
                f"#{slot.number} misses in the instruction cache: {slot.wait} cycles"
            )

    def _predict_in_fetch(self, slot: Slot) -> None:
        """Looks the address up in the branch target buffer, which knows the target before decode."""
        entry = self.targets.lookup(slot.pc)
        if entry is None:
            return
        target, conditional = entry
        if conditional:
            slot.guess = self.predictor.predict(slot.pc, target)
            if not slot.guess:
                return
        slot.predicted_pc = target

    def _new_fetch(self, pc: int) -> Slot:
        self._fetched += 1
        return Slot(pc=pc, number=self._fetched)
