"""The cache: sets of lines in front of main memory, with hit and miss statistics."""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from cachesim.config import CacheConfig, ConfigError
from cachesim.memory import AddressError, MainMemory
from cachesim.policies import make_policy

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from cachesim.trace import TraceEntry

KINDS = {"I": "fetches", "R": "reads", "W": "writes"}
MISS_CAUSES = ("compulsory", "capacity", "conflict")


@dataclass
class Line:
    """One line of the cache: the block it holds and what the policies need to know about it."""

    valid: bool = False
    dirty: bool = False
    tag: int = 0
    data: bytearray = field(default_factory=bytearray)
    loaded_at: int = 0
    last_used: int = 0
    uses: int = 0


@dataclass(frozen=True)
class AccessResult:
    """What one access did. `way` is None when a write miss went to memory without a line."""

    number: int
    kind: str
    address: int
    size: int
    tag: int
    set_index: int
    offset: int
    hit: bool
    way: int | None
    miss_cause: str | None
    evicted_tag: int | None
    wrote_back: bool
    data: bytes


@dataclass
class Stats:
    """Counts of a run. Memory traffic is counted in blocks and in bytes."""

    accesses: dict[str, int] = field(default_factory=lambda: dict.fromkeys(KINDS, 0))
    hits: dict[str, int] = field(default_factory=lambda: dict.fromkeys(KINDS, 0))
    causes: dict[str, int] = field(default_factory=lambda: dict.fromkeys(MISS_CAUSES, 0))
    evictions: int = 0
    blocks_read: int = 0
    blocks_written_back: int = 0
    words_written: int = 0
    bytes_read: int = 0
    bytes_written: int = 0

    def misses(self, kind: str) -> int:
        return self.accesses[kind] - self.hits[kind]

    @property
    def total_accesses(self) -> int:
        return sum(self.accesses.values())

    @property
    def total_hits(self) -> int:
        return sum(self.hits.values())

    @property
    def total_misses(self) -> int:
        return self.total_accesses - self.total_hits

    @property
    def hit_rate(self) -> float:
        """Hits over accesses, from 0 to 1; 0 when there was no access."""
        return self.total_hits / self.total_accesses if self.total_accesses else 0.0

    @property
    def miss_rate(self) -> float:
        return 1 - self.hit_rate if self.total_accesses else 0.0


class Cache:
    """A cache in front of a main memory, built from a CacheConfig.

    Each access goes to one set, chosen by the index bits of its address, and looks for a valid line
    whose tag matches. On a miss, the block comes from memory into the first invalid line of the set,
    or into the line the replacement policy chooses; a dirty line goes back to memory first.

    Every miss is also given a cause: compulsory when the block was never in the cache, conflict
    when a fully associative LRU cache with as many lines would still hold it, and capacity
    otherwise. That second cache, the shadow, sees the same accesses and only keeps block numbers.
    """

    def __init__(self, config: CacheConfig, memory: MainMemory | None = None) -> None:
        if memory is None:
            memory = MainMemory(config.memory_size, config.block_size)
        if memory.size != config.memory_size or memory.block_size != config.block_size:
            raise ConfigError(
                "the main memory must have the memory size and block size of the cache"
            )
        self.config = config
        self.memory = memory
        self.policy = make_policy(config.replacement, config.seed)
        self.sets = [[Line() for _ in range(config.ways)] for _ in range(config.sets)]
        self.stats = Stats()
        self.clock = 0
        self._been_cached: set[int] = set()
        self._shadow: OrderedDict[int, None] = OrderedDict()

    # ------------------------------------------------------------ accesses

    def access(self, kind: str, address: int, size: int = 4, data: bytes | None = None):
        """Serves one access: an instruction fetch (I), a data read (R) or a data write (W).

        A write may carry the bytes it writes; without them, the contents stay as they were and only
        the traffic is counted. Returns an AccessResult; raises AddressError when the access falls
        outside memory or crosses the end of a block.
        """
        kind = kind.upper()
        if kind not in KINDS:
            raise ValueError(f"unknown access kind {kind!r}; use I, R or W")
        if size < 1:
            raise ValueError(f"an access has at least one byte, not {size}")
        if data is not None and (kind != "W" or len(data) != size):
            raise ValueError("only a write carries data, and as many bytes as its size")
        config = self.config
        self.memory.check(address, size)
        tag, index, offset = config.split(address)
        if offset + size > config.block_size:
            raise AddressError(
                f"the access of {size} bytes at 0x{address:x} crosses the end of a "
                f"{config.block_size}-byte block; use larger blocks or aligned addresses"
            )

        self.clock += 1
        stats = self.stats
        stats.accesses[kind] += 1
        lines = self.sets[index]
        block = address // config.block_size
        way = next((w for w, line in enumerate(lines) if line.valid and line.tag == tag), None)
        hit = way is not None
        allocate = hit or kind != "W" or config.write_allocate
        cause = None if hit else self._cause(block)
        self._update_shadow(block, allocate)

        evicted_tag = None
        wrote_back = False
        if hit:
            stats.hits[kind] += 1
            line = lines[way]
            line.last_used = self.clock
            line.uses += 1
        else:
            stats.causes[cause] += 1
        if not hit and allocate:
            way = self._free_way(lines)
            line = lines[way]
            if line.valid:
                stats.evictions += 1
                evicted_tag = line.tag
                wrote_back = line.dirty
                if line.dirty:
                    self._write_back(line, index)
            line.data = self.memory.read_block(block)
            stats.blocks_read += 1
            stats.bytes_read += config.block_size
            line.valid, line.dirty, line.tag = True, False, tag
            line.loaded_at = line.last_used = self.clock
            line.uses = 1
            self._been_cached.add(block)

        if not allocate:
            self._write_through(address, size, data)
            out = bytes(data or b"")
        else:
            if kind == "W":
                if data is not None:
                    line.data[offset : offset + size] = data
                if config.write_back:
                    line.dirty = True
                else:
                    self._write_through(address, size, data)
            out = bytes(line.data[offset : offset + size])

        return AccessResult(
            number=stats.total_accesses,
            kind=kind,
            address=address,
            size=size,
            tag=tag,
            set_index=index,
            offset=offset,
            hit=hit,
            way=way if allocate else None,
            miss_cause=cause,
            evicted_tag=evicted_tag,
            wrote_back=wrote_back,
            data=out,
        )

    def fetch(self, address: int, size: int = 4) -> bytes:
        return self.access("I", address, size).data

    def read(self, address: int, size: int = 4) -> bytes:
        return self.access("R", address, size).data

    def write(self, address: int, data: bytes) -> AccessResult:
        return self.access("W", address, len(data), bytes(data))

    def replay(
        self,
        entries: Iterable[TraceEntry],
        on_access: Callable[[AccessResult], None] | None = None,
    ) -> None:
        """Serves every access of a trace, in order, and calls `on_access` after each one."""
        for entry in entries:
            result = self.access(entry.kind, entry.address, entry.size)
            if on_access is not None:
                on_access(result)

    def flush(self) -> int:
        """Writes every dirty line back to memory, as at the end of a program; returns how many."""
        flushed = 0
        for index, lines in enumerate(self.sets):
            for line in lines:
                if line.valid and line.dirty:
                    self._write_back(line, index)
                    flushed += 1
        return flushed

    # ------------------------------------------------------------ inspection

    def lookup(self, address: int) -> tuple[int, int] | None:
        """The set and way that hold the block of `address`, without counting an access."""
        tag, index, _ = self.config.split(address)
        for way, line in enumerate(self.sets[index]):
            if line.valid and line.tag == tag:
                return index, way
        return None

    def dirty_lines(self) -> int:
        return sum(line.valid and line.dirty for lines in self.sets for line in lines)

    def counters(self, index: int) -> list[int | None]:
        """The replacement counter of each line of set `index`, as the policy shows it."""
        return self.policy.counters(self.sets[index])

    # ------------------------------------------------------------ helpers

    def _free_way(self, lines: list[Line]) -> int:
        for way, line in enumerate(lines):
            if not line.valid:
                return way
        return self.policy.victim(lines)

    def _write_back(self, line: Line, index: int) -> None:
        number = self.config.block_address(line.tag, index) // self.config.block_size
        self.memory.write_block(number, line.data)
        line.dirty = False
        self.stats.blocks_written_back += 1
        self.stats.bytes_written += self.config.block_size

    def _write_through(self, address: int, size: int, data: bytes | None) -> None:
        if data is not None:
            self.memory.poke(address, data)
        self.stats.words_written += 1
        self.stats.bytes_written += size

    def _cause(self, block: int) -> str:
        if block not in self._been_cached:
            return "compulsory"
        if block in self._shadow:
            return "conflict"
        return "capacity"

    def _update_shadow(self, block: int, allocate: bool) -> None:
        if block in self._shadow:
            self._shadow.move_to_end(block)
        elif allocate:
            self._shadow[block] = None
            if len(self._shadow) > self.config.lines:
                self._shadow.popitem(last=False)
