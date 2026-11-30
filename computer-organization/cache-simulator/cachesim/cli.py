"""The command line: run a trace, step through it, compare policies, or explain an address."""

from __future__ import annotations

import argparse
import sys
import time

from cachesim.cache import Cache
from cachesim.config import (
    MAPPINGS,
    REPLACEMENT_POLICIES,
    WRITE_POLICIES,
    CacheConfig,
    ConfigError,
    format_size,
    is_power_of_two,
    parse_size,
)
from cachesim.memory import AddressError
from cachesim.trace import TraceError, read_trace
from cachesim.view import (
    Palette,
    format_access,
    format_amat,
    format_explain,
    format_sets,
    format_stats,
    format_traffic,
    percent,
    table,
    wants_color,
)

DESCRIPTION = """\
A cache memory simulator. It replays a trace of memory accesses (one 'I|R|W address [size]' per
line, as rars-trace writes them) through a cache whose size, mapping, replacement and write
policies are chosen below, and reports hits, misses, memory traffic and the lines of each set."""

EXAMPLES = """\
examples:
  python -m cachesim run traces/snack-drawer.trace
  python -m cachesim run traces/matrix-columns.trace --cache-size 256 --mapping direct
  python -m cachesim step traces/ping-pong.trace --cache-size 64 --ways 2 --limit 6
  python -m cachesim compare traces/matrix-rows.trace --cache-size 256 --skip-fetches
  python -m cachesim explain 0x10010044 --cache-size 1KiB --block-size 32 --ways 2"""


def _size(text: str) -> int:
    try:
        return parse_size(text)
    except ConfigError as error:
        raise argparse.ArgumentTypeError(str(error)) from None


def _address(text: str) -> int:
    try:
        return int(text, 0)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"cannot read the address {text!r}; write it as 0x1000 or 4096"
        ) from None


def _cache_options() -> argparse.ArgumentParser:
    parent = argparse.ArgumentParser(add_help=False)
    group = parent.add_argument_group("cache")
    group.add_argument(
        "--cache-size",
        type=_size,
        default=1024,
        metavar="SIZE",
        help="bytes of data the cache holds, such as 256 or 4KiB (default 1KiB)",
    )
    group.add_argument(
        "--block-size",
        type=_size,
        default=16,
        metavar="SIZE",
        help="bytes per block and line, a power of two (default 16)",
    )
    group.add_argument(
        "--mapping", choices=MAPPINGS, help="where a block may go (default set-associative)"
    )
    group.add_argument(
        "--ways", type=int, metavar="N", help="lines per set of a set-associative cache (default 4)"
    )
    group.add_argument(
        "--policy",
        choices=REPLACEMENT_POLICIES,
        default="lru",
        help="which line leaves a full set (default lru)",
    )
    group.add_argument(
        "--write",
        choices=WRITE_POLICIES,
        default="write-back",
        help="when a write reaches memory (default write-back)",
    )
    allocate = group.add_mutually_exclusive_group()
    allocate.add_argument(
        "--write-allocate",
        dest="write_allocate",
        action="store_true",
        default=None,
        help="bring the block in on a write miss (default with write-back)",
    )
    allocate.add_argument(
        "--no-write-allocate",
        dest="write_allocate",
        action="store_false",
        help="send a write miss straight to memory (default with write-through)",
    )
    group.add_argument(
        "--memory-size",
        type=_size,
        default=1 << 32,
        metavar="SIZE",
        help="bytes of main memory, a power of two (default 4GiB, 32-bit addresses)",
    )
    group.add_argument(
        "--seed", type=int, default=1, help="seed of the random replacement policy (default 1)"
    )
    parent.add_argument(
        "--no-color", action="store_true", help="plain output; the NO_COLOR variable does the same"
    )
    return parent


def _trace_options() -> argparse.ArgumentParser:
    parent = argparse.ArgumentParser(add_help=False)
    parent.add_argument("trace", help="trace file, or - for standard input")
    parent.add_argument(
        "--skip-fetches",
        action="store_true",
        help="skip instruction fetches (I) and replay data accesses only",
    )
    return parent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m cachesim",
        description=DESCRIPTION,
        epilog=EXAMPLES,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    commands = parser.add_subparsers(dest="command", metavar="command")
    cache, trace = _cache_options(), _trace_options()

    run = commands.add_parser(
        "run", parents=[trace, cache], help="replay a trace and show the statistics and the cache"
    )
    run.add_argument(
        "--sets",
        choices=("used", "all", "none"),
        default="used",
        help="which sets to show at the end (default used: those with a valid line)",
    )
    run.add_argument(
        "--flush",
        action="store_true",
        help="write the dirty lines back at the end, as a program that exits",
    )
    run.add_argument(
        "--hit-time",
        type=float,
        default=1.0,
        metavar="CYCLES",
        help="cycles of a hit, for the average access time (default 1)",
    )
    run.add_argument(
        "--miss-penalty",
        type=float,
        metavar="CYCLES",
        help="extra cycles of a miss; when given, the average access time is shown",
    )

    step = commands.add_parser(
        "step", parents=[trace, cache], help="replay a trace one access at a time, showing each set"
    )
    step.add_argument("--limit", type=int, metavar="N", help="stop after N accesses")
    step.add_argument(
        "--animate",
        action="store_true",
        help="on a terminal, redraw the whole cache after each access",
    )
    step.add_argument(
        "--delay",
        type=float,
        default=None,
        metavar="SECONDS",
        help="pause between accesses (default: wait for Enter when animating)",
    )

    compare = commands.add_parser(
        "compare",
        parents=[trace, cache],
        help="hit rate of every policy and associativity on one trace",
    )
    del compare  # takes only the common options

    explain = commands.add_parser(
        "explain", parents=[cache], help="split an address into tag, index and offset"
    )
    explain.add_argument("address", type=_address, help="address, such as 0x10010044")
    return parser


def config_from(args: argparse.Namespace, **changes: object) -> CacheConfig:
    options = {
        "cache_size": args.cache_size,
        "block_size": args.block_size,
        "mapping": args.mapping,
        "ways": args.ways,
        "replacement": args.policy,
        "write_policy": args.write,
        "write_allocate": args.write_allocate,
        "memory_size": args.memory_size,
        "seed": args.seed,
    }
    options.update(changes)
    return CacheConfig.build(**options)


def load(args: argparse.Namespace):
    entries = read_trace(args.trace)
    if args.skip_fetches:
        entries = [entry for entry in entries if entry.kind != "I"]
    return entries


def command_run(args: argparse.Namespace, palette: Palette) -> int:
    config = config_from(args)
    entries = load(args)
    cache = Cache(config)
    cache.replay(entries)
    flushed = cache.flush() if args.flush else None
    out = [palette.paint("bold", line) for line in config.describe()]
    skipped = " (instruction fetches skipped)" if args.skip_fetches else ""
    out += [f"Trace: {args.trace}, {len(entries)} accesses{skipped}", ""]
    out += format_stats(cache.stats, palette)
    out += [""] + format_traffic(cache, palette)
    if flushed is not None:
        out.append(f"  {flushed} dirty lines written back by --flush")
    if args.miss_penalty is not None:
        out += ["", format_amat(cache.stats, args.hit_time, args.miss_penalty)]
    if args.sets != "none":
        out += [""] + format_sets(cache, palette, args.sets)
    print("\n".join(out))
    return 0


def command_step(args: argparse.Namespace, palette: Palette) -> int:
    config = config_from(args)
    entries = load(args)
    if args.limit is not None:
        entries = entries[: max(0, args.limit)]
    cache = Cache(config)
    animate = args.animate and sys.stdout.isatty()
    if args.animate and not animate:
        print("(--animate needs a terminal; showing the accesses one after another)")
    wait_for_enter = animate and args.delay is None and sys.stdin.isatty()
    header = [palette.paint("bold", line) for line in config.describe()]
    if not animate:
        print("\n".join(header))
    for entry in entries:
        result = cache.access(entry.kind, entry.address, entry.size)
        style = "hit" if result.hit else "miss"
        stats = cache.stats
        running = (
            f"hits {stats.total_hits}, misses {stats.total_misses}, "
            f"hit rate {percent(stats.total_hits, stats.total_accesses)}"
        )
        if animate:
            highlight = None if result.way is None else (result.set_index, result.way, style)
            screen = header + ["", format_access(result, cache, palette), running, ""]
            screen += format_sets(cache, palette, "used", highlight)
            sys.stdout.write("\033[H\033[2J" + "\n".join(screen) + "\n")
            sys.stdout.flush()
            if wait_for_enter:
                if input("Enter: next access, q: quit ").strip().lower() == "q":
                    break
            else:
                time.sleep(args.delay if args.delay is not None else 0.5)
            continue
        lines = ["", format_access(result, cache, palette)]
        if result.way is not None:
            highlight = (result.set_index, result.way, style)
            lines += _one_set(cache, result.set_index, highlight, palette)
        print("\n".join(lines))
        if args.delay:
            time.sleep(args.delay)
    stats = cache.stats
    print()
    print(
        f"Accesses: {stats.total_accesses}, hits: {stats.total_hits}, misses: {stats.total_misses}, "
        f"hit rate: {percent(stats.total_hits, stats.total_accesses)}"
    )
    return 0


def _one_set(cache: Cache, index: int, highlight, palette: Palette) -> list[str]:
    lines = cache.sets[index]
    counters = cache.counters(index)
    config = cache.config
    rows, styles = [], []
    for way, line in enumerate(lines):
        if line.valid:
            tag = f"0x{line.tag:0{max(1, (config.tag_bits + 3) // 4)}x}"
            counter = "-" if counters[way] is None else counters[way]
        else:
            tag = counter = "-"
        rows.append([way, int(line.valid), int(line.dirty), tag, counter])
        styles.append(highlight[2] if way == highlight[1] else (None if line.valid else "dim"))
    headers = ["way", "V", "D", "tag", cache.policy.counter]
    return table(headers, rows, ">>><>", palette, styles, indent="      ")


def command_compare(args: argparse.Namespace, palette: Palette) -> int:
    base = config_from(args)
    entries = load(args)
    lines = base.lines
    ways = [
        w for w in (1, 2, 4, 8, 16) if w < lines and lines % w == 0 and is_power_of_two(lines // w)
    ] + [lines]
    headers = ["policy"] + [
        "direct" if w == 1 else ("fully" if w == lines else f"{w}-way") for w in ways
    ]
    rows = []
    rates: list[list[float]] = []
    for policy in REPLACEMENT_POLICIES:
        row_rates = []
        for w in ways:
            config = config_from(args, mapping=None, ways=w, replacement=policy)
            cache = Cache(config)
            cache.replay(entries)
            row_rates.append(cache.stats.hit_rate)
        rates.append(row_rates)
        rows.append([policy] + [f"{100 * r:.2f} %" for r in row_rates])
    skipped = " (instruction fetches skipped)" if args.skip_fetches else ""
    allocate = "write-allocate" if base.write_allocate else "no-write-allocate"
    title = (
        f"Cache: {format_size(base.cache_size)} in {lines} lines of {base.block_size} bytes, "
        f"{base.write_policy} with {allocate}"
    )
    out = [
        palette.paint("bold", title),
        f"Trace: {args.trace}, {len(entries)} accesses{skipped}",
        "Hit rate of each replacement policy for each number of ways:",
    ]
    out += table(headers, rows, "<" + ">" * len(ways), palette)
    winners = []
    for column, name in enumerate(headers[1:]):
        best = max(row[column] for row in rates)
        names = [
            p for p, row in zip(REPLACEMENT_POLICIES, rates, strict=True) if row[column] == best
        ]
        if len(names) < len(REPLACEMENT_POLICIES):
            winners.append(f"{name}: {', '.join(names)}")
    if winners:
        out.append("Best: " + "; ".join(winners) + ". In the other columns every policy ties.")
    else:
        out.append("Every policy gives the same hit rate for each number of ways.")
    print("\n".join(out))
    return 0


def command_explain(args: argparse.Namespace, palette: Palette) -> int:
    config = config_from(args)
    if not 0 <= args.address < config.memory_size:
        raise AddressError(
            f"the address 0x{args.address:x} falls outside the main memory; "
            "use --memory-size to make it larger"
        )
    print("\n".join(format_explain(args.address, config, palette)))
    return 0


COMMANDS = {
    "run": command_run,
    "step": command_step,
    "compare": command_compare,
    "explain": command_explain,
}


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    palette = Palette(wants_color(args.no_color, sys.stdout))
    try:
        return COMMANDS[args.command](args, palette)
    except (ConfigError, TraceError, AddressError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"error: cannot read {error.filename}: {error.strerror}", file=sys.stderr)
        return 2
    except (KeyboardInterrupt, EOFError):
        print()
        return 130
