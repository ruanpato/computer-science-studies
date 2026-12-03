"""What the tests share: running a program, and reading how it ran in RARS."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from pipesim.catalog import WORK, Program
from pipesim.image import Image, parse_image, read_image
from pipesim.memory import MemorySystem
from pipesim.pipeline import CAUSES, Pipeline
from pipesim.predictors import TargetBuffer, make_predictor
from pipesim.system import System


class Recorder(MemorySystem):
    """A memory that keeps its data accesses, as lines of a memory trace."""

    def __init__(self, *args, **options) -> None:
        super().__init__(*args, **options)
        self.accesses: list[str] = []

    def read(self, address: int, size: int) -> tuple[bytes, int]:
        self.accesses.append(f"R 0x{address:08x} {size}\n")
        return super().read(address, size)

    def write(self, address: int, data: bytes) -> int:
        self.accesses.append(f"W 0x{address:08x} {len(data)}\n")
        return super().write(address, data)


def make(
    image: Image,
    stdin: str = "",
    *,
    predictor: str = "not-taken",
    entries: int = 64,
    btb: int = 0,
    forwarding: bool = True,
    **memory,
) -> Pipeline:
    return Pipeline(
        Recorder(image, **memory),
        System(stdin),
        make_predictor(predictor, entries),
        TargetBuffer(btb),
        forwarding,
    )


def run(image: Image, stdin: str = "", **options) -> Pipeline:
    pipeline = make(image, stdin, **options)
    pipeline.run()
    return pipeline


def explained(pipeline: Pipeline) -> int:
    """The cycles that the counts explain: every one must have an instruction or a cause."""
    stats = pipeline.stats
    return stats.instructions + 4 + sum(stats.bubbles[cause] for cause in CAUSES)


def image_of(program: Program) -> Image:
    return read_image(program.image)


def digest(lines: list[str]) -> str:
    return hashlib.blake2b("".join(lines).encode(), digest_size=8).hexdigest()


@dataclass
class Recorded:
    """What RARS says about a run: programs/recorded/<name>.txt."""

    values: dict[str, str]
    registers: list[int]
    memory: dict[int, int]
    output: str


def recorded(program: Program) -> Recorded:
    text = (WORK / "programs" / "recorded" / f"{program.name}.txt").read_text(encoding="utf-8")
    head, output = text.split("output\n", 1)
    lines = head.splitlines()
    values = dict(line.split() for line in lines if not line.startswith("D "))
    final = "\n".join(line for line in lines if line.startswith("D "))
    # An image needs an instruction, so the final memory borrows one.
    memory = parse_image(f"T 0x00400000 00000073\n{final}", program.name).data
    registers = [0, *(int(values[f"x{number}"], 16) for number in range(1, 32))]
    return Recorded(values, registers, {a: w for a, w in memory.items() if w}, output)
