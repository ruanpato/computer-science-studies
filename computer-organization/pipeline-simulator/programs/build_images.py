"""Assembles the programs of the catalog with RARS and records how they run there.

    python3 build_images.py            writes images/ and recorded/ again
    python3 build_images.py --check    makes them in build/ and fails when one differs
    python3 build_images.py FILE.s...  assembles a program of yours into build/<first file>.img

It runs in the riscv image, which has RARS and the Go compiler that builds tatuc, the Tatu compiler.
images/<name>.img is the machine code and the data of a program, in the format of pipesim/image.py.
recorded/<name>.txt is what RARS says about a run: the exit status, the counts of its memory trace, a
digest of the instructions it ran and of the data it read and wrote, the registers and the memory at the
end, and the output. The text that RARS gives to each instruction is compared with the one of pipesim.
"""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from pipesim.catalog import PROGRAMS, REPOSITORY, Program
from pipesim.image import TEXT_START, Image, format_image
from pipesim.isa import decode

DATA_START = 0x10010000
STACK = (0x7FFFE000, 0x80000000)
BUILD = HERE / "build"


def rars(arguments: list[str], folder: Path, stdin: str = "", tool: str = "rars"):
    """Runs RARS with Java preferences of its own, as two runs at once would share their lock."""
    prefs = folder / "prefs"
    (prefs / ".java" / ".userPrefs").mkdir(parents=True, exist_ok=True)
    environment = {**os.environ, "JAVA_TOOL_OPTIONS": f"-Djava.util.prefs.userRoot={prefs}"}
    return subprocess.run(
        [tool, *arguments],
        check=False,
        input=stdin,
        capture_output=True,
        text=True,
        env=environment,
    )


def words(path: Path) -> list[int]:
    return [int(line, 16) for line in path.read_text().split()] if path.exists() else []


def assemble(files: list[Path], name: str, folder: Path) -> Image:
    """The machine code and the data of a program, as RARS assembles it, and not yet run."""
    text, data, listing = (folder / part for part in ("text", "data", "listing"))
    dumps = []
    for segment, kind, path in (
        (".text", "HexText", text),
        (".data", "HexText", data),
        (".text", "SegmentWindow", listing),
    ):
        dumps += ["dump", segment, kind, str(path)]
    done = rars(["a", "ae2", *dumps, *map(str, files)], folder)
    if done.returncode or not text.exists():
        raise SystemExit(f"RARS does not assemble {name}:\n{done.stdout}{done.stderr}")
    code = words(text)
    check_text(listing, len(code), name)
    values = enumerate(words(data))
    return Image(name, code, {DATA_START + 4 * i: word for i, word in values if word})


def check_text(listing: Path, count: int, name: str) -> None:
    """Compares each instruction of the listing of RARS with what `decode` makes of its word."""
    compared = 0
    for line in listing.read_text().splitlines():
        match = re.match(r"0x([0-9a-f]{8})  0x([0-9a-f]{8})  (\S+) ?(\S*)", line)
        if not match:
            continue
        address, word, op, operands = match.groups()
        expected = [op, *(_number(part) for part in re.split(r"[,()]", operands) if part)]
        instruction = decode(int(word, 16))
        actual = [instruction.op, *_operands(instruction)]
        if expected != actual:
            raise SystemExit(f"{name}, 0x{address}: RARS reads {expected} and pipesim {actual}")
        compared += 1
    if compared != count:
        raise SystemExit(f"{name}: {compared} of its {count} instructions were in the listing")


def _number(text: str) -> int:
    value = int(text.removeprefix("x"), 0)
    return value - (1 << 32) if value >> 31 else value


def _operands(instruction) -> list[int]:
    """The operands in the order RARS writes them."""
    i = instruction
    if i.kind == "ecall":
        return []
    if i.op in ("lui", "auipc"):
        return [i.rd, i.imm >> 12]
    return {
        "load": [i.rd, i.imm, i.rs1],
        "store": [i.rs2, i.imm, i.rs1],
        "branch": [i.rs1, i.rs2, i.imm],
        "jal": [i.rd, i.imm],
        "jalr": [i.rd, i.rs1, i.imm],
        "alu": [i.rd, i.rs1, i.rs2 if i.word & 0x7F == 0x33 else i.imm],
    }[i.kind]


def record(files: list[Path], image: Image, stdin: str, folder: Path) -> str:
    """How RARS runs the program, as the text of recorded/<name>.txt."""
    trace, data, stack = (folder / part for part in ("trace", "final-data", "final-stack"))
    sources = [str(path) for path in files]
    traced = rars([str(trace), *sources], folder, stdin, "rars-trace")
    dumps = ["dump", ".data", "HexText", str(data)]
    dumps += ["dump", f"0x{STACK[0]:x}-0x{STACK[1] - 4:x}", "HexText", str(stack)]
    registers = [f"x{number}" for number in range(1, 32)]
    done = rars(["me", "hex", *registers, *dumps, *sources], folder, stdin)
    values = re.findall(r"^x(\d+)\t0x([0-9a-f]{8})$", done.stdout + done.stderr, re.MULTILINE)
    if len(values) != 31:
        raise SystemExit(f"RARS does not run {image.name}:\n{done.stdout}{done.stderr}")

    accesses = trace.read_text().splitlines(keepends=True)
    fetches = [line for line in accesses if line.startswith("I")]
    others = [line for line in accesses if not line.startswith("I")]
    memory = dict(zip(range(DATA_START, 1 << 32, 4), words(data), strict=False))
    memory |= dict(zip(range(STACK[0], STACK[1], 4), words(stack), strict=False))
    lines = [
        f"status {traced.returncode}",
        f"instructions {len(fetches)}",
        f"reads {sum(line.startswith('R') for line in others)}",
        f"writes {sum(line.startswith('W') for line in others)}",
        f"instruction-digest {digest(fetches)}",
        f"data-digest {digest(others)}",
        *(f"x{number} {value}" for number, value in values),
    ]
    final = format_image(Image(image.name, [], memory))
    return "\n".join(lines) + "\n" + final + "output\n" + traced.stdout + program_errors(traced)


def program_errors(done) -> str:
    """What the program itself wrote on standard error, without the line Java adds."""
    lines = done.stderr.splitlines(keepends=True)
    return "".join(line for line in lines if not line.startswith("Picked up JAVA_TOOL_OPTIONS"))


def digest(lines: list[str]) -> str:
    """Eight bytes that tell two sequences of accesses apart."""
    return hashlib.blake2b("".join(lines).encode(), digest_size=8).hexdigest()


def build_tatuc(folder: Path) -> Path:
    tatuc = folder / "tatuc"
    subprocess.run(
        ["go", "build", "-buildvcs=false", "-o", str(tatuc), "./cmd/tatuc"],
        cwd=REPOSITORY / "compilers/back-end",
        check=True,
    )
    return tatuc


def make(program: Program, tatuc: Path) -> tuple[str, str]:
    """The text of the image and of the recorded run of a program."""
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        files = program.files()
        if program.group == "compiled":
            assembly = folder / f"{program.name}.s"
            subprocess.run(
                [str(tatuc), "asm", "-o", str(assembly), str(files[0])],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            files = [assembly]
        image = assemble(files, program.name, folder)
        comments = [f"{program.name}: {program.about}", "Sources: " + " ".join(program.sources)]
        return format_image(image, comments), record(files, image, program.input_text(), folder)


def build_catalog(check: bool) -> int:
    target = BUILD if check else HERE
    for part in ("images", "recorded"):
        (target / part).mkdir(parents=True, exist_ok=True)
    failed = 0
    with tempfile.TemporaryDirectory() as folder, ThreadPoolExecutor(4) as pool:
        tatuc = build_tatuc(Path(folder))
        results = pool.map(lambda program: make(program, tatuc), PROGRAMS)
        for program, texts in zip(PROGRAMS, results, strict=True):
            differs = []
            for part, text in zip(("images", "recorded"), texts, strict=True):
                file = f"{part}/{program.name}.{'img' if part == 'images' else 'txt'}"
                (target / file).write_text(text, encoding="utf-8", newline="\n")
                committed = HERE / file
                if check and (not committed.exists() or committed.read_text("utf-8") != text):
                    differs.append(file)
            count = re.search(r"^instructions (\d+)$", texts[1], re.MULTILINE).group(1)
            if differs:
                failed += 1
                print(f"FAILED  {program.name}: build/ differs from {' and '.join(differs)}")
            else:
                print(f"ok      {program.name}: {count} instructions run in RARS")
    print(f"\n{len(PROGRAMS) - failed} programs agree, {failed} differ." if check else "")
    return 1 if failed else 0


def build_own(files: list[str]) -> int:
    paths = [Path(file) for file in files]
    for path in paths:
        if not path.exists():
            raise SystemExit(f"there is no file {path}; give paths from {HERE}")
    BUILD.mkdir(exist_ok=True)
    image = BUILD / f"{paths[0].stem}.img"
    with tempfile.TemporaryDirectory() as folder:
        program = assemble(paths, paths[0].stem, Path(folder))
    image.write_text(format_image(program, [f"Sources: {' '.join(files)}"]), "utf-8", newline="\n")
    print(f"Wrote build/{image.name}: {len(program.text)} instructions from 0x{TEXT_START:08x}.")
    print("Run it with:")
    work = HERE.parent.relative_to(REPOSITORY).as_posix()
    print(f"  ./run {work} run run programs/build/{image.name}")
    return 0


def main(arguments: list[str]) -> int:
    if arguments and not arguments[0].startswith("-"):
        return build_own(arguments)
    if arguments not in ([], ["--check"]):
        print(__doc__)
        return 0 if arguments in (["-h"], ["--help"]) else 2
    return build_catalog(check=bool(arguments))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
