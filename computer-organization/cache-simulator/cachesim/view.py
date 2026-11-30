"""Text views of the cache: statistics, the lines of each set, one access, and an address split."""

from __future__ import annotations

import os
from typing import TYPE_CHECKING, ClassVar

from cachesim.cache import KINDS, MISS_CAUSES

if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import TextIO

    from cachesim.cache import AccessResult, Cache, Stats
    from cachesim.config import CacheConfig


class Palette:
    """ANSI colours, or none at all when `enabled` is false."""

    CODES: ClassVar[dict[str, str]] = {
        "bold": "1",
        "dim": "2",
        "hit": "32",
        "miss": "31",
        "dirty": "33",
        "head": "36",
    }

    def __init__(self, enabled: bool) -> None:
        self.enabled = enabled

    def paint(self, style: str | None, text: str) -> str:
        if not self.enabled or not style:
            return text
        return f"\033[{self.CODES[style]}m{text}\033[0m"


def wants_color(no_color: bool, stream: TextIO) -> bool:
    """Colours only on a terminal, and never with --no-color or the NO_COLOR variable."""
    return not no_color and not os.environ.get("NO_COLOR") and stream.isatty()


def percent(part: int, whole: int) -> str:
    return f"{100 * part / whole:.2f} %" if whole else "-"


def table(
    headers: Sequence[str],
    rows: Sequence[Sequence[object]],
    align: str,
    palette: Palette,
    styles: Sequence[str | None] | None = None,
    indent: str = "  ",
) -> list[str]:
    """Aligned columns: `align` has one letter per column, < for left and > for right."""
    cells = [[str(cell) for cell in row] for row in rows]
    widths = [max([len(h)] + [len(row[i]) for row in cells]) for i, h in enumerate(headers)]

    def line(values: Sequence[str]) -> str:
        padded = [
            value.ljust(width) if side == "<" else value.rjust(width)
            for value, width, side in zip(values, widths, align, strict=True)
        ]
        return "  ".join(padded).rstrip()

    out = [indent + palette.paint("head", line(headers))]
    for i, row in enumerate(cells):
        style = styles[i] if styles else None
        out.append(indent + palette.paint(style, line(row)))
    return out


def format_stats(stats: Stats, palette: Palette) -> list[str]:
    rows = []
    for kind, name in KINDS.items():
        accesses, hits = stats.accesses[kind], stats.hits[kind]
        misses = accesses - hits
        rows.append(
            [
                f"{name} ({kind})",
                accesses,
                hits,
                misses,
                percent(hits, accesses),
                percent(misses, accesses),
            ]
        )
    total, hits = stats.total_accesses, stats.total_hits
    rows.append(
        ["total", total, hits, total - hits, percent(hits, total), percent(total - hits, total)]
    )
    headers = ["access", "count", "hits", "misses", "hit rate", "miss rate"]
    out = [palette.paint("bold", "Accesses")]
    out += table(headers, rows, "<>>>>>", palette, [None, None, None, "bold"])
    misses = stats.total_misses
    out += ["", palette.paint("bold", "Misses by cause")]
    cause_rows = [
        [cause, stats.causes[cause], percent(stats.causes[cause], misses)] for cause in MISS_CAUSES
    ]
    out += table(["cause", "misses", "share"], cause_rows, "<>>", palette)
    return out


def format_traffic(cache: Cache, palette: Palette) -> list[str]:
    stats = cache.stats
    block = cache.config.block_size
    rows = [
        ["blocks read", stats.blocks_read, stats.blocks_read * block],
        ["blocks written back", stats.blocks_written_back, stats.blocks_written_back * block],
        [
            "words written",
            stats.words_written,
            stats.bytes_written - stats.blocks_written_back * block,
        ],
        ["lines evicted", stats.evictions, "-"],
        ["dirty lines left", cache.dirty_lines(), "-"],
    ]
    out = [palette.paint("bold", "Main memory traffic")]
    out += table(["what", "count", "bytes"], rows, "<>>", palette)
    return out


def format_amat(stats: Stats, hit_time: float, miss_penalty: float) -> str:
    amat = hit_time + stats.miss_rate * miss_penalty
    return (
        f"Average access time: {hit_time:g} + {100 * stats.miss_rate:.2f} % x {miss_penalty:g}"
        f" = {amat:.2f} cycles"
    )


def _hex(value: int, bits: int) -> str:
    return f"0x{value:0{max(1, (bits + 3) // 4)}x}"


def format_sets(
    cache: Cache,
    palette: Palette,
    which: str = "used",
    highlight: tuple[int, int, str] | None = None,
) -> list[str]:
    """The lines of the cache, set by set: valid bit, dirty bit, tag, block and policy counter.

    `which` is "all" or "used" (the sets with a valid line); `highlight` is (set, way, style).
    """
    config = cache.config
    policy = cache.policy
    rows, styles = [], []
    for index, lines in enumerate(cache.sets):
        shown = which == "all" or any(line.valid for line in lines)
        if highlight and highlight[0] == index:
            shown = True
        if not shown:
            continue
        counters = policy.counters(lines)
        for way, line in enumerate(lines):
            if line.valid:
                tag = _hex(line.tag, config.tag_bits)
                start = _hex(config.block_address(line.tag, index), config.address_bits)
                counter = "-" if counters[way] is None else counters[way]
            else:
                tag = start = counter = "-"
            rows.append(
                [
                    index if way == 0 else "",
                    way,
                    int(line.valid),
                    int(line.dirty),
                    tag,
                    start,
                    counter,
                ]
            )
            if highlight and (index, way) == highlight[:2]:
                styles.append(highlight[2])
            elif not line.valid:
                styles.append("dim")
            else:
                styles.append("dirty" if line.dirty else None)
    title = f"Cache contents ({config.replacement.upper()}: {policy.meaning})"
    out = [palette.paint("bold", title)]
    if not rows:
        return out + ["  no line is valid yet"]
    headers = ["set", "way", "V", "D", "tag", "block", policy.counter]
    return out + table(headers, rows, ">>>><<>", palette, styles)


def format_access(result: AccessResult, cache: Cache, palette: Palette) -> str:
    config = cache.config
    head = (
        f"#{result.number:<4} {result.kind} {_hex(result.address, config.address_bits)}"
        f" ({result.size} B)  tag {_hex(result.tag, config.tag_bits)}"
        f"  set {result.set_index}  offset {result.offset}  "
    )
    if result.hit:
        outcome = palette.paint("hit", f"hit in way {result.way}")
    elif result.way is None:
        outcome = palette.paint(
            "miss", f"miss ({result.miss_cause}): not allocated, written to memory"
        )
    else:
        outcome = f"miss ({result.miss_cause}): "
        if result.evicted_tag is not None:
            outcome += f"tag {_hex(result.evicted_tag, config.tag_bits)} leaves way {result.way}"
            outcome += ", written back first, " if result.wrote_back else ", "
            outcome += "block loaded"
        else:
            outcome += f"block loaded into way {result.way}"
        outcome = palette.paint("miss", outcome)
    return head + outcome


def format_explain(address: int, config: CacheConfig, palette: Palette) -> list[str]:
    """How an address splits into tag, index and offset, and where its block may go."""
    tag, index, offset = config.split(address)
    rows = []
    for name, bits, value in (
        ("tag", config.tag_bits, tag),
        ("index", config.index_bits, index),
        ("offset", config.offset_bits, offset),
    ):
        binary = format(value, f"0{bits}b") if bits else "-"
        rows.append([name, bits, binary, _hex(value, bits) if name == "tag" else value])
    start = config.block_address(tag, index)
    end = start + config.block_size - 1
    if config.mapping == "direct":
        where = f"which can only go to line {index}"
    elif config.mapping == "fully-associative":
        where = f"which can go to any of the {config.lines} lines"
    else:
        where = f"which can only go to set {index}, in any of its {config.ways} ways"
    width = config.address_bits
    return [
        palette.paint("bold", f"Address {_hex(address, width)} in a {width}-bit address space"),
        *table(["field", "bits", "binary", "value"], rows, "<><>", palette),
        f"It lies in the block of bytes {_hex(start, width)} to {_hex(end, width)},",
        f"{where}.",
    ]
