"""The command line: run a program, draw its diagram, step through it, or compare the choices."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from pipesim.catalog import PROGRAMS, Program, load
from pipesim.image import TEXT_START, Image, ImageError
from pipesim.isa import decode, disassemble
from pipesim.memory import DEFAULT_PENALTY, MemorySystem, ProgramError
from pipesim.pipeline import DATA, Pipeline
from pipesim.predictors import PREDICTORS, TargetBuffer, make_predictor
from pipesim.sequential import Sequential
from pipesim.system import System
from pipesim.view import LEGEND, Diagram, format_caches, format_cycle, format_report

if TYPE_CHECKING:
    from collections.abc import Sequence

# `pipesim.memory` made the package of the cache simulator importable.
from cachesim import CacheConfig, ConfigError, parse_size  # isort: skip
from cachesim.config import REPLACEMENT_POLICIES, WRITE_POLICIES  # isort: skip
from cachesim.view import Palette, percent, table, wants_color  # isort: skip

DESCRIPTION = """\
A model of a five-stage RISC-V pipeline: fetch, decode, execute, memory and write-back. It runs the
RISC-V programs of this repository, or one of yours, and says where the cycles went: data hazards,
branches, jumps and cache misses."""

EXAMPLES = """\
examples:
  python -m pipesim list
  python -m pipesim run sort --predictor two-bit
  python -m pipesim diagram load-branch --no-forwarding
  python -m pipesim step countdown
  python -m pipesim run matrix-columns --dcache 256 --ways 1 --miss-penalty 20
  python -m pipesim predictors sort fibonacci tatu-gcd
  python -m pipesim forwarding"""


class UsageError(Exception):
    """A command line that cannot be obeyed."""


def _size(text: str) -> int:
    try:
        return parse_size(text)
    except ConfigError as error:
        raise argparse.ArgumentTypeError(str(error)) from None


def _count(text: str) -> int:
    if not text.isdecimal() or int(text) < 1:
        raise argparse.ArgumentTypeError(f"{text!r} is not a whole number from 1 on")
    return int(text)


def _machine_options() -> argparse.ArgumentParser:
    parent = argparse.ArgumentParser(add_help=False)
    group = parent.add_argument_group("the pipeline")
    group.add_argument(
        "--no-forwarding",
        dest="forwarding",
        action="store_false",
        help="an operand comes from the register file alone, so decode waits for it longer",
    )
    group.add_argument(
        "--predictor",
        choices=PREDICTORS,
        default="not-taken",
        help="how the direction of a conditional branch is guessed (default not-taken)",
    )
    group.add_argument(
        "--entries",
        type=_count,
        default=64,
        metavar="N",
        help="counters of the one-bit and two-bit predictors, a power of two (default 64)",
    )
    group.add_argument(
        "--btb",
        type=int,
        default=0,
        metavar="N",
        help="entries of a branch target buffer, which knows the target in fetch (default 0, none)",
    )
    parent.add_argument(
        "--no-color", action="store_true", help="plain output; the NO_COLOR variable does the same"
    )
    caches = parent.add_argument_group("the caches, of the cache simulator")
    caches.add_argument(
        "--icache", type=_size, metavar="SIZE", help="bytes of an instruction cache (default none)"
    )
    caches.add_argument(
        "--dcache", type=_size, metavar="SIZE", help="bytes of a data cache (default none)"
    )
    caches.add_argument(
        "--block-size", type=_size, default=16, metavar="SIZE", help="bytes per block (default 16)"
    )
    caches.add_argument("--ways", type=_count, metavar="N", help="lines per set (default 4)")
    caches.add_argument("--policy", choices=REPLACEMENT_POLICIES, default="lru")
    caches.add_argument("--write", choices=WRITE_POLICIES, default="write-back")
    caches.add_argument(
        "--miss-penalty",
        type=_count,
        default=DEFAULT_PENALTY,
        metavar="N",
        help=f"cycles the pipeline waits for a block (default {DEFAULT_PENALTY})",
    )
    return parent


def _program_options() -> argparse.ArgumentParser:
    parent = argparse.ArgumentParser(add_help=False)
    parent.add_argument("program", help="a name from `list`, or the path of an image file")
    parent.add_argument(
        "--input",
        metavar="FILE",
        help="what the program reads, - for standard input (default: its input in the catalog, or none)",
    )
    return parent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m pipesim",
        description=DESCRIPTION,
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    commands = parser.add_subparsers(dest="command", metavar="command")
    machine, program = _machine_options(), _program_options()

    commands.add_parser("list", help="the programs that come with the simulator")

    show = commands.add_parser("show", help="the instructions and the data of a program")
    show.add_argument("program", help="a name from `list`, or the path of an image file")

    run = commands.add_parser(
        "run", parents=[program, machine], help="run a program and report where the cycles went"
    )
    run.add_argument(
        "--check",
        action="store_true",
        help="also run it in the plain interpreter and compare registers, memory and output",
    )

    diagram = commands.add_parser(
        "diagram", parents=[program, machine], help="which stage holds each instruction, by cycle"
    )
    diagram.add_argument(
        "--from", dest="first", type=_count, default=1, metavar="CYCLE", help="(default 1)"
    )
    diagram.add_argument(
        "--cycles", type=_count, default=24, metavar="N", help="how many cycles (default 24)"
    )

    step = commands.add_parser(
        "step",
        parents=[program, machine],
        help="one cycle at a time: the stages, the pipeline registers and what happened",
    )
    step.add_argument(
        "--from", dest="first", type=_count, default=1, metavar="CYCLE", help="(default 1)"
    )
    step.add_argument(
        "--cycles", type=_count, metavar="N", help="stop after so many cycles (default: the end)"
    )

    for name, text in (
        ("predictors", "compare the predictors: how many branches each guesses, and the cycles"),
        ("forwarding", "compare the cycles with and without forwarding"),
    ):
        compare = commands.add_parser(name, parents=[machine], help=text)
        compare.add_argument(
            "programs", nargs="*", help="names from `list` (default: all but the short ones)"
        )
    return parser


# -------------------------------------------------------------------- building a run


def _caches(args: argparse.Namespace) -> dict[str, object]:
    def config(size: int | None) -> CacheConfig | None:
        if size is None:
            return None
        return CacheConfig.build(
            cache_size=size,
            block_size=args.block_size,
            ways=args.ways,
            replacement=args.policy,
            write_policy=args.write,
        )

    return {
        "icache": config(args.icache),
        "dcache": config(args.dcache),
        "penalty": args.miss_penalty,
    }


def build(
    args: argparse.Namespace,
    image: Image,
    stdin: str,
    predictor: str | None = None,
    forwarding: bool | None = None,
) -> Pipeline:
    return Pipeline(
        MemorySystem(image, **_caches(args)),
        System(stdin),
        make_predictor(predictor or args.predictor, args.entries),
        TargetBuffer(args.btb),
        args.forwarding if forwarding is None else forwarding,
    )


def _load(name: str) -> tuple[Image, Program | None]:
    try:
        return load(name)
    except (FileNotFoundError, IsADirectoryError, PermissionError):
        raise UsageError(
            f"there is no program or image file {name!r}; `python -m pipesim list` shows the names"
        ) from None


def _stdin(args: argparse.Namespace, program: Program | None) -> str:
    if args.input == "-":
        return sys.stdin.read()
    if args.input is not None:
        return Path(args.input).read_text(encoding="utf-8")
    return program.input_text() if program else ""


def _describe(args: argparse.Namespace, pipeline: Pipeline) -> list[str]:
    predictor = pipeline.predictor
    table_size = f"; {args.entries} counters" if hasattr(predictor, "table") else ""
    out = [
        f"Operands: {'with' if pipeline.forwarding else 'without'} forwarding",
        f"Predictor: {predictor.name} ({predictor.meaning}{table_size})",
    ]
    if args.btb:
        out.append(f"Branch target buffer: {args.btb} entries")
    for name, cache in (("Instruction", pipeline.memory.icache), ("Data", pipeline.memory.dcache)):
        if cache is not None:
            shape = cache.config.describe()[0].removeprefix("Cache: ")
            out.append(f"{name} cache: {shape}")
            out.append(f"  {cache.config.describe()[1]}")
    if pipeline.memory.icache or pipeline.memory.dcache:
        out.append(f"A miss waits {args.miss_penalty} cycles for its block")
    return out


# -------------------------------------------------------------------- commands


def command_list(args: argparse.Namespace, palette: Palette) -> int:
    del args
    rows = []
    for program in PROGRAMS:
        instructions = len(load(program.name)[0].text)
        rows.append([program.name, instructions, program.group, program.about])
    print("\n".join(table(["program", "words", "written", "what it does"], rows, "<><<", palette)))
    print("\nRun one with: python -m pipesim run sort")
    return 0


def command_show(args: argparse.Namespace, palette: Palette) -> int:
    image, _ = _load(args.program)
    rows = []
    for i, word in enumerate(image.text):
        address = TEXT_START + 4 * i
        rows.append([f"0x{address:08x}", f"{word:08x}", disassemble(decode(word), address)])
    out = table(["address", "word", "instruction"], rows, "<<<", palette)
    data = [[f"0x{address:08x}", f"{word:08x}"] for address, word in sorted(image.data.items())]
    if data:
        out += ["", *table(["address", "data"], data, "<<", palette)]
    print("\n".join(out))
    return 0


def command_run(args: argparse.Namespace, palette: Palette) -> int:
    image, program = _load(args.program)
    stdin = _stdin(args, program)
    pipeline = build(args, image, stdin)
    status = pipeline.run()
    about = f": {program.about}" if program else ""
    out = [palette.paint("bold", f"{image.name}{about}"), *_describe(args, pipeline), ""]
    out += [palette.paint("bold", f"Output (exit status {status})")]
    out += [f"  | {line}" for line in pipeline.system.output.splitlines()]
    out += ["", *format_report(pipeline.stats, palette)]
    caches = format_caches(pipeline.memory, palette)
    out += ["", *caches] if caches else []
    print("\n".join(out))
    return compare_with_interpreter(image, stdin, pipeline) if args.check else 0


def compare_with_interpreter(image: Image, stdin: str, pipeline: Pipeline) -> int:
    plain = Sequential(image, stdin)
    plain.run()
    differences = [
        name
        for name, mine, other in (
            ("the instructions", pipeline.stats.instructions, plain.retired),
            ("the registers", pipeline.registers, plain.registers),
            ("the output", pipeline.system.output, plain.system.output),
            ("the exit status", pipeline.system.status, plain.system.status),
            ("the memory", pipeline.memory.contents(), plain.memory.contents()),
        )
        if mine != other
    ]
    print()
    if differences:
        print(f"The plain interpreter disagrees on {', '.join(differences)}.")
        return 1
    print("The plain interpreter ends with the same registers, memory and output.")
    return 0


def command_diagram(args: argparse.Namespace, palette: Palette) -> int:
    image, program = _load(args.program)
    pipeline = build(args, image, _stdin(args, program))
    diagram = Diagram(args.first, args.cycles)
    while not pipeline.finished and pipeline.stats.cycles < diagram.last:
        pipeline.cycle()
        diagram.record(pipeline)
    width = shutil.get_terminal_size().columns if sys.stdout.isatty() else None
    out = [palette.paint("bold", image.name), *_describe(args, pipeline), ""]
    out += [*diagram.lines(palette, width), "", LEGEND]
    if pipeline.finished:
        stats = pipeline.stats
        stalls = stats.bubbles[DATA]
        lost = stats.cycles - stats.instructions - stats.fill - stalls
        out.append(
            f"{stats.cycles} cycles = {stats.instructions} instructions + {stats.fill} to fill the "
            f"pipeline + {stalls} waiting for operands + {lost} lost to branches, jumps and caches"
        )
    print("\n".join(out))
    return 0


def command_step(args: argparse.Namespace, palette: Palette) -> int:
    image, program = _load(args.program)
    pipeline = build(args, image, _stdin(args, program))
    pipeline.narrate = True
    asks = sys.stdin.isatty() and sys.stdout.isatty()
    last = None if args.cycles is None else args.first + args.cycles - 1
    print("\n".join([palette.paint("bold", image.name), *_describe(args, pipeline)]))
    skip_to = args.first
    while not pipeline.finished and (last is None or pipeline.stats.cycles < last):
        pipeline.cycle()
        if pipeline.stats.cycles < skip_to and not pipeline.finished:
            continue
        print("\n" + "\n".join(format_cycle(pipeline, palette)))
        if asks and not pipeline.finished:
            answer = input("Enter: next cycle, a number: go on to that cycle, q: quit ").strip()
            if answer.lower() == "q":
                return 0
            skip_to = int(answer) if answer.isdecimal() else 0
    print()
    if not pipeline.finished:
        print(f"Stopped after cycle {pipeline.stats.cycles}; the program goes on.")
        return 0
    print("\n".join(format_report(pipeline.stats, palette)))
    return 0


def _chosen(names: Sequence[str]) -> list[tuple[Image, Program]]:
    chosen = list(names) or [program.name for program in PROGRAMS if program.group != "short"]
    out = []
    for name in chosen:
        image, program = _load(name)
        if program is None:
            raise UsageError("a comparison takes names from `list`, whose input is known")
        out.append((image, program))
    return out


def command_predictors(args: argparse.Namespace, palette: Palette) -> int:
    rates, cycles = [], []
    branches = dict.fromkeys(PREDICTORS, 0)
    right = dict.fromkeys(PREDICTORS, 0)
    totals = dict.fromkeys(PREDICTORS, 0)
    for image, program in _chosen(args.programs):
        rate, count = [], []
        for name in PREDICTORS:
            pipeline = build(args, image, program.input_text(), predictor=name)
            pipeline.run()
            stats = pipeline.stats
            hits = stats.branches - stats.mispredicted
            branches[name] += stats.branches
            right[name] += hits
            totals[name] += stats.cycles
            rate.append(percent(hits, stats.branches))
            count.append(stats.cycles)
        rates.append(
            [program.name, stats.branches, percent(stats.branches_taken, stats.branches), *rate]
        )
        cycles.append([program.name, stats.instructions, *count])
    total = sum(row[1] for row in rates)
    rates.append(["all", total, "", *(percent(right[n], branches[n]) for n in PREDICTORS)])
    cycles.append(["all", sum(row[1] for row in cycles), *totals.values()])
    styles = [None] * (len(rates) - 1) + ["bold"]
    out = [
        f"Operands: {'with' if args.forwarding else 'without'} forwarding; {args.entries} counters"
    ]
    if args.btb:
        out[0] += f"; a branch target buffer of {args.btb} entries"
    out += ["", palette.paint("bold", "Conditional branches guessed right")]
    headers = ["program", "branches", "taken", *PREDICTORS]
    out += table(headers, rates, "<" + ">" * (len(headers) - 1), palette, styles)
    out += ["", palette.paint("bold", "Cycles")]
    headers = ["program", "instructions", *PREDICTORS]
    out += table(headers, cycles, "<" + ">" * (len(headers) - 1), palette, styles)
    print("\n".join(out))
    return 0


def command_forwarding(args: argparse.Namespace, palette: Palette) -> int:
    rows = []
    sums = [0] * 5
    for image, program in _chosen(args.programs):
        runs = []
        for forwarding in (False, True):
            pipeline = build(args, image, program.input_text(), forwarding=forwarding)
            pipeline.run()
            runs.append(pipeline.stats)
        without, with_it = runs
        counts = [
            with_it.instructions,
            *(without.bubbles[DATA], without.cycles),
            *(with_it.bubbles[DATA], with_it.cycles),
        ]
        sums = [a + b for a, b in zip(sums, counts, strict=True)]
        rows.append(_forwarding_row(program.name, counts))
    rows.append(_forwarding_row("all", sums))
    headers = ["program", "instructions", "stalls without", "cycles", "CPI"]
    headers += ["stalls with", "cycles", "CPI", "speed-up"]
    styles = [None] * (len(rows) - 1) + ["bold"]
    out = [
        f"Predictor: {args.predictor}. Stalls are cycles in which decode waits for an operand.",
        "",
    ]
    out += table(headers, rows, "<" + ">" * (len(headers) - 1), palette, styles)
    print("\n".join(out))
    return 0


def _forwarding_row(name: str, counts: Sequence[int]) -> list[object]:
    instructions, stalls, cycles, stalls_with, cycles_with = counts
    return [
        *(name, instructions, stalls, cycles, f"{cycles / instructions:.3f}"),
        *(stalls_with, cycles_with, f"{cycles_with / instructions:.3f}"),
        f"{cycles / cycles_with:.3f}",
    ]


COMMANDS = {
    "list": command_list,
    "show": command_show,
    "run": command_run,
    "diagram": command_diagram,
    "step": command_step,
    "predictors": command_predictors,
    "forwarding": command_forwarding,
}


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    palette = Palette(wants_color(getattr(args, "no_color", False), sys.stdout))
    try:
        return COMMANDS[args.command](args, palette)
    except (ConfigError, ImageError, ProgramError, UsageError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"error: cannot read {error.filename}: {error.strerror}", file=sys.stderr)
        return 2
    except (KeyboardInterrupt, EOFError):
        print()
        return 130
