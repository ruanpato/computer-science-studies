"""The programs whose images come with this work: their sources in the repository, and their input."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from pipesim.image import Image, read_image

WORK = Path(__file__).resolve().parents[1]
REPOSITORY = WORK.parents[1]
IMAGES = WORK / "programs" / "images"

RISCV = "computer-organization/riscv"
STIRLING = "computer-organization/stirling-triangles"
TRACES = "computer-organization/cache-simulator/traces"
SHORT = "computer-organization/pipeline-simulator/programs/short"
SAMPLES = "compilers/tatu-language/samples"
EXAMPLES = "compilers/back-end/examples"


@dataclass(frozen=True)
class Program:
    """A program of the repository. A source may be a pattern, and the first one holds the entry."""

    name: str
    about: str
    sources: tuple[str, ...]
    stdin: str | None = None
    group: str = "short"

    @property
    def image(self) -> Path:
        return IMAGES / f"{self.name}.img"

    def files(self) -> list[Path]:
        return [path for source in self.sources for path in sorted(REPOSITORY.glob(source))]

    def input_text(self) -> str:
        return (REPOSITORY / self.stdin).read_text(encoding="utf-8") if self.stdin else ""


def _short(name: str, about: str) -> Program:
    return Program(name, about, (f"{SHORT}/{name}.s",))


def _riscv(name: str, about: str) -> Program:
    sources = (f"{RISCV}/programs/{name}.s", f"{RISCV}/lib/*.s")
    return Program(name, about, sources, f"{RISCV}/tests/input/{name}.example.in", "by hand")


def _stirling(program: str, case: str, name: str, about: str) -> Program:
    sources = (f"{STIRLING}/programs/{program}.s", f"{STIRLING}/lib/*.s", f"{RISCV}/lib/io.s")
    return Program(name, about, sources, f"{STIRLING}/tests/input/{case}.in", "by hand")


def _matrix(order: str) -> Program:
    source = f"{TRACES}/programs/matrix_{order}.s"
    about = f"adds up a 16 x 16 matrix by {order}, as in the cache simulator"
    return Program(f"matrix-{order}", about, (source,), None, "by hand")


def _tatu(folder: str, name: str, about: str) -> Program:
    return Program(f"tatu-{name}", about, (f"{folder}/{name}.tatu",), None, "compiled")


PROGRAMS = (
    _short("independent", "five instructions that need nothing from each other"),
    _short("chain", "each instruction uses the result of the one before it"),
    _short("load-use", "a load, and an instruction that needs its value at once"),
    _short("load-gap", "the same, with one instruction in between"),
    _short("branch-taken", "one branch, taken"),
    _short("branch-not-taken", "one branch, not taken"),
    _short("load-branch", "a load, and a branch on its value, taken"),
    _short("call", "a call and a return"),
    _short("countdown", "a loop that goes round four times"),
    _short("nested-loops", "a loop of three turns inside a loop of four"),
    _short("instructions", "every instruction of RV32IM on edge values"),
    _riscv("minimum", "the smallest of six values"),
    _riscv("swap", "two positions of an array exchanged"),
    _riscv("sort", "twelve values sorted by selection"),
    _riscv("factorial", "5! by recursion, multiplying by shifts and adds"),
    _riscv("fibonacci", "fib(10) by two recursive calls"),
    _riscv("multiply", "13 x 11 by shifts and adds"),
    _riscv("times_table", "the times table of 7"),
    _riscv("triangle", "Floyd's triangle with five rows"),
    _stirling("words", "words.second", "stirling-words", "8 rows of Stirling numbers, in 32 bits"),
    _stirling(
        "triangle",
        "triangle.example",
        "stirling-triangle",
        "5 rows of Stirling numbers, in 64 bits",
    ),
    _matrix("rows"),
    _matrix("columns"),
    _tatu(EXAMPLES, "pantry", "an armadillo eats until the pantry is empty"),
    _tatu(EXAMPLES, "tunnels", "the dead ends of forking tunnels, by recursion"),
    _tatu(EXAMPLES, "crumbs", "a division by zero that ends the program with status 1"),
    _tatu(SAMPLES, "factorial", "the factorials up to 12!"),
    _tatu(SAMPLES, "gcd", "greatest common divisors by recursion"),
    _tatu(SAMPLES, "stirling-second", "the numbers of stirling-words, compiled"),
)


def find(name: str) -> Program | None:
    return next((program for program in PROGRAMS if program.name == name), None)


def load(name: str) -> tuple[Image, Program | None]:
    """The image of a program of the catalog, or the one in a file."""
    program = find(name)
    return (read_image(program.image), program) if program else (read_image(name), None)
