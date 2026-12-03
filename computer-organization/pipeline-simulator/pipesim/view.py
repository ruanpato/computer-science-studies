"""Text views of a run: the report, the diagram of instructions and cycles, and one cycle in detail."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from cachesim.view import Palette, percent, table

from pipesim.isa import ACCESS_SIZE, REGISTER_NAMES, disassemble
from pipesim.pipeline import BRANCH, DATA, DATA_MISS, FETCH_MISS, JUMP, STAGES

if TYPE_CHECKING:
    from cachesim import Cache

    from pipesim.memory import MemorySystem
    from pipesim.pipeline import Pipeline, Slot, Stats

STAGE_STYLES = {"IF": "head", "ID": "dirty", "EX": "hit", "ME": "bold", "WB": "dim"}


# ---------------------------------------------------------------- the report


def format_report(stats: Stats, palette: Palette) -> list[str]:
    """Where the cycles of a run went, and how the branches did."""
    rows = [
        ["instructions", stats.instructions, "one per cycle when nothing is in the way"],
        ["filling the pipeline", stats.fill, "before the first write-back"],
        ["stalls: data hazards", stats.bubbles[DATA], "decode waits for an operand"],
        ["flushes: branches", stats.bubbles[BRANCH], "the fetch followed another path"],
        ["flushes: jumps", stats.bubbles[JUMP], "jal and jalr, whose target comes late"],
        ["stalls: instruction cache", stats.bubbles[FETCH_MISS], "fetch waits for a block"],
        ["stalls: data cache", stats.bubbles[DATA_MISS], "memory waits for a block"],
        ["cycles", stats.cycles, f"{stats.cpi:.3f} per instruction (CPI)"],
    ]
    styles = [None] * 7 + ["bold"]
    out = [palette.paint("bold", "Cycles")]
    out += table(["what", "count", "where it comes from"], rows, "<><", palette, styles)
    right = stats.branches - stats.mispredicted
    rows = [
        ["conditional branches", stats.branches, f"{stats.branches_taken} taken"],
        ["guessed right", right, percent(right, stats.branches)],
        ["mispredicted", stats.mispredicted, percent(stats.mispredicted, stats.branches)],
        ["jumps (jal, jalr)", stats.jumps, "always taken"],
        [
            "times the fetch was sent back",
            stats.flushes,
            f"{stats.flushed} instructions thrown away",
        ],
    ]
    out += ["", palette.paint("bold", "Branches")]
    return out + table(["what", "count", ""], rows, "<><", palette)


def format_caches(memory: MemorySystem, palette: Palette) -> list[str]:
    """The hits and misses of the caches that the run had."""
    caches: list[tuple[str, Cache | None]] = [
        ("instructions", memory.icache),
        ("data", memory.dcache),
    ]
    rows = []
    for name, cache in caches:
        if cache is not None:
            stats = cache.stats
            rows.append(
                [
                    name,
                    stats.total_accesses,
                    stats.total_hits,
                    stats.total_misses,
                    percent(stats.total_hits, stats.total_accesses),
                    stats.blocks_read,
                    stats.blocks_written_back,
                ]
            )
    if not rows:
        return []
    headers = ["cache", "accesses", "hits", "misses", "hit rate", "blocks read", "written back"]
    return [palette.paint("bold", "Caches"), *table(headers, rows, "<>>>>>>", palette)]


# ---------------------------------------------------------------- the diagram


@dataclass
class Row:
    """The life of one fetched instruction: its stage in each cycle."""

    number: int
    text: str
    start: int
    cells: list[str] = field(default_factory=list)
    flushed: bool = False


class Diagram:
    """Records which instruction is in which stage in each cycle, for the cycles of a window.

    The columns are cycles and the rows are instructions in the order of their fetch. A stage in lower
    case repeats the cycle before: the instruction waits there. `--` is the cycle in which an
    instruction fetched on the wrong path is gone.
    """

    def __init__(self, first: int = 1, cycles: int = 24) -> None:
        self.first = first
        self.last = first + cycles - 1
        self._rows: dict[int, Row] = {}
        self._alive: dict[int, str] = {}

    def record(self, pipeline: Pipeline) -> None:
        """Call it after each cycle."""
        now = pipeline.stats.cycles
        seen: dict[int, str] = {}
        for stage, slot in zip(STAGES, pipeline.shown, strict=True):
            if slot:
                seen[slot.number] = stage
        if self.first <= now <= self.last:
            for slot in pipeline.shown:
                if slot and slot.number not in self._rows:
                    text = disassemble(slot.instruction, slot.pc)
                    self._rows[slot.number] = Row(slot.number, text, now)
            for number, row in self._rows.items():
                stage = seen.get(number)
                before = self._alive.get(number)
                if stage is not None:
                    row.cells.append(stage.lower() if stage == before else stage)
                elif before not in (None, "WB"):
                    row.cells.append("--")
                    row.flushed = True
        self._alive = seen

    def lines(self, palette: Palette, width: int | None = None) -> list[str]:
        rows = [self._rows[number] for number in sorted(self._rows)]
        if not rows:
            return [f"The program ended before cycle {self.first}."]
        last = max(row.start + len(row.cells) - 1 for row in rows)
        texts = [f"{row.number:>4} {row.text}" for row in rows]
        left = max(len(text) for text in texts)
        if width is not None:
            last = min(last, self.first + max(1, (width - left - 2) // 3) - 1)
        cycles = range(self.first, last + 1)
        head = " " * left + " " + "".join(f"{cycle % 100:>3}" for cycle in cycles)
        out = [palette.paint("head", head)]
        for row, text in zip(rows, texts, strict=True):
            cells = [""] * (row.start - self.first) + row.cells
            line = text.ljust(left) + " "
            if row.flushed:
                line = palette.paint("miss", line)
            for cell in cells[: len(cycles)]:
                style = "miss" if row.flushed else STAGE_STYLES.get(cell.upper())
                line += " " + palette.paint(style, cell.rjust(2)) if cell else "   "
            out.append(line.rstrip())
        return out


LEGEND = (
    "A stage in lower case repeats the one before it: the instruction waits there. "
    "-- is an instruction thrown away."
)


# ---------------------------------------------------------------- one cycle


def describe(slot: Slot) -> str:
    """What a stage holds: an instruction with its number, or a bubble with its cause."""
    if not slot:
        return f"(bubble: {slot.cause})"
    return f"#{slot.number} {disassemble(slot.instruction, slot.pc)}"


def format_cycle(pipeline: Pipeline, palette: Palette) -> list[str]:
    """The five stages during the last cycle, and the pipeline registers after it."""
    fe, _, ex, me, wb = pipeline.shown
    work = {
        "IF": f"0x{fe.pc:08x}" if fe else "",
        "ID": "",
        "EX": _execute_note(ex),
        "ME": _memory_note(me),
        "WB": _write_note(wb),
    }
    rows, styles = [], []
    for stage, slot in zip(STAGES, pipeline.shown, strict=True):
        rows.append([stage, describe(slot), work[stage] if slot else ""])
        styles.append(None if slot else "dim")
    out = [palette.paint("bold", f"Cycle {pipeline.stats.cycles}")]
    out += table(["stage", "instruction", "what it does"], rows, "<<<", palette, styles)
    out += [f"  > {event}" for event in pipeline.events]
    if pipeline.finished:
        return [*out, "  > the program ends"]
    out += table(
        ["register", "instruction", "what it keeps for the next cycle"],
        [
            ["IF/ID", describe(pipeline.de), _fetched(pipeline.de)],
            ["ID/EX", describe(pipeline.ex), _decoded(pipeline.ex)],
            ["EX/MEM", describe(pipeline.me), _executed(pipeline.me)],
            ["MEM/WB", describe(pipeline.wb), _write_note(pipeline.wb)],
        ],
        "<<<",
        palette,
        [None if slot else "dim" for slot in (pipeline.de, pipeline.ex, pipeline.me, pipeline.wb)],
    )
    return out


def _hex(value: int) -> str:
    return f"0x{value:08x}"


def _fetched(slot: Slot) -> str:
    return f"pc {_hex(slot.pc)}, word {slot.instruction.word:08x}" if slot else ""


def _decoded(slot: Slot) -> str:
    if not slot:
        return ""
    parts = [f"{REGISTER_NAMES[r]} = {_hex(value)}" for r, value in slot.operands.items()]
    if slot.instruction.imm:
        parts.append(f"constant {slot.instruction.imm}")
    return ", ".join(parts)


def _execute_note(slot: Slot) -> str:
    if not slot:
        return ""
    kind = slot.instruction.kind
    if kind in ("load", "store"):
        return f"address {_hex(slot.result)}"
    if kind in ("branch", "ecall", "illegal"):
        return {"branch": "compares", "ecall": "", "illegal": ""}[kind]
    return f"result {_hex(slot.result)}"


def _executed(slot: Slot) -> str:
    if not slot:
        return ""
    note = _execute_note(slot)
    if slot.instruction.kind == "store":
        note += f", to write {_hex(slot.b)}"
    return "" if slot.instruction.kind == "branch" else note


def _memory_note(slot: Slot) -> str:
    if not slot:
        return ""
    kind, op = slot.instruction.kind, slot.instruction.op
    if kind == "load":
        return f"reads {ACCESS_SIZE[op]} bytes at {_hex(slot.result)}"
    if kind == "store":
        return f"writes {ACCESS_SIZE[op]} bytes at {_hex(slot.result)}"
    return "serves the system call" if kind == "ecall" else "passes on"


def _write_note(slot: Slot) -> str:
    if not slot:
        return ""
    destination = slot.instruction.destination
    return (
        f"{REGISTER_NAMES[destination]} = {_hex(slot.value)}" if destination else "writes nothing"
    )
