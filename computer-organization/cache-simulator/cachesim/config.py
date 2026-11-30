"""The geometry and the policies of a cache, and the split of an address into tag, index and offset."""

from __future__ import annotations

from dataclasses import dataclass

MAPPINGS = ("direct", "set-associative", "fully-associative")
REPLACEMENT_POLICIES = ("lru", "fifo", "mru", "lfu", "random")
WRITE_POLICIES = ("write-back", "write-through")

_UNITS = {
    "": 1,
    "b": 1,
    "k": 1024,
    "kb": 1024,
    "kib": 1024,
    "m": 1024**2,
    "mb": 1024**2,
    "mib": 1024**2,
    "g": 1024**3,
    "gb": 1024**3,
    "gib": 1024**3,
}


class ConfigError(ValueError):
    """A cache or memory configuration that cannot be built."""


def parse_size(text: str) -> int:
    """Reads a size in bytes such as 64, 64B, 4K, 4KiB or 1MiB (the units are powers of 1024)."""
    cleaned = text.strip().lower().replace(" ", "")
    digits = len(cleaned) - len(cleaned.lstrip("0123456789"))
    number, unit = cleaned[:digits], cleaned[digits:]
    if not number or unit not in _UNITS:
        raise ConfigError(
            f"cannot read the size {text!r}; write it in bytes, such as 64, 4KiB or 1MiB"
        )
    return int(number) * _UNITS[unit]


def format_size(size: int) -> str:
    """Writes a size in the largest unit that divides it: 1024 is 1 KiB, 48 is 48 B."""
    for unit, factor in (("GiB", 1024**3), ("MiB", 1024**2), ("KiB", 1024)):
        if size >= factor and size % factor == 0:
            return f"{size // factor} {unit}"
    return f"{size} B"


def is_power_of_two(number: int) -> bool:
    return number > 0 and number & (number - 1) == 0


def log2(number: int) -> int:
    """The base-2 logarithm of a power of two."""
    return number.bit_length() - 1


@dataclass(frozen=True)
class CacheConfig:
    """A cache of `cache_size` bytes in blocks of `block_size` bytes, with `ways` lines per set.

    One way is a direct-mapped cache; as many ways as lines is a fully associative cache. The number
    of sets must be a power of two, so that the index is a field of the address; the number of ways
    need not be, so a fully associative cache of three lines is allowed.
    """

    cache_size: int = 1024
    block_size: int = 16
    ways: int = 4
    replacement: str = "lru"
    write_policy: str = "write-back"
    write_allocate: bool = True
    memory_size: int = 1 << 32
    seed: int = 1

    def __post_init__(self) -> None:
        if not is_power_of_two(self.block_size):
            raise ConfigError(
                f"the block size must be a power of two, such as 16 or 64, not {self.block_size}"
            )
        if self.cache_size <= 0 or self.cache_size % self.block_size:
            raise ConfigError(
                f"the cache size ({self.cache_size} B) must be a positive multiple "
                f"of the block size ({self.block_size} B)"
            )
        if self.ways < 1 or self.lines % self.ways:
            raise ConfigError(
                f"{self.lines} lines cannot be shared out in sets of {self.ways} ways; "
                "choose a number of ways that divides the number of lines"
            )
        if not is_power_of_two(self.sets):
            raise ConfigError(
                f"{self.lines} lines in sets of {self.ways} ways give {self.sets} sets, "
                "which is not a power of two; change the cache size or the number of ways"
            )
        if not is_power_of_two(self.memory_size) or self.memory_size < self.sets * self.block_size:
            raise ConfigError(
                "the main memory size must be a power of two and hold at least one block "
                f"per set ({self.sets * self.block_size} B), not {self.memory_size}"
            )
        if self.replacement not in REPLACEMENT_POLICIES:
            raise ConfigError(
                f"unknown replacement policy {self.replacement!r}; "
                f"use one of {', '.join(REPLACEMENT_POLICIES)}"
            )
        if self.write_policy not in WRITE_POLICIES:
            raise ConfigError(
                f"unknown write policy {self.write_policy!r}; use {' or '.join(WRITE_POLICIES)}"
            )

    @classmethod
    def build(
        cls,
        *,
        cache_size: int = 1024,
        block_size: int = 16,
        mapping: str | None = None,
        ways: int | None = None,
        replacement: str = "lru",
        write_policy: str = "write-back",
        write_allocate: bool | None = None,
        memory_size: int = 1 << 32,
        seed: int = 1,
    ) -> CacheConfig:
        """Builds a configuration from a mapping name, as the command line gives it.

        A direct-mapped cache has one way and a fully associative cache has one set; a
        set-associative cache has `ways` ways, four by default. Without `write_allocate`,
        write-back allocates on a write miss and write-through does not.
        """
        if not is_power_of_two(block_size) or cache_size <= 0 or cache_size % block_size:
            cls(cache_size=cache_size, block_size=block_size, ways=1)  # raises the error
        lines = cache_size // block_size
        if mapping is None:
            mapping = "set-associative" if ways is None or 1 < ways < lines else ""
        if mapping == "direct":
            if ways not in (None, 1):
                raise ConfigError(
                    "a direct-mapped cache has one way; drop --ways "
                    "or use --mapping set-associative"
                )
            ways = 1
        elif mapping == "fully-associative":
            if ways not in (None, lines):
                raise ConfigError(
                    f"a fully associative cache of {lines} lines has {lines} ways; "
                    "drop --ways or use --mapping set-associative"
                )
            ways = lines
        elif mapping == "set-associative":
            ways = min(4, lines) if ways is None else ways
        elif mapping:
            raise ConfigError(f"unknown mapping {mapping!r}; use one of {', '.join(MAPPINGS)}")
        if write_allocate is None:
            write_allocate = write_policy == "write-back"
        return cls(
            cache_size=cache_size,
            block_size=block_size,
            ways=ways if ways is not None else 1,
            replacement=replacement,
            write_policy=write_policy,
            write_allocate=write_allocate,
            memory_size=memory_size,
            seed=seed,
        )

    @property
    def lines(self) -> int:
        return self.cache_size // self.block_size

    @property
    def sets(self) -> int:
        return self.lines // self.ways

    @property
    def mapping(self) -> str:
        if self.ways == 1:
            return "direct"
        if self.sets == 1:
            return "fully-associative"
        return "set-associative"

    @property
    def offset_bits(self) -> int:
        return log2(self.block_size)

    @property
    def index_bits(self) -> int:
        return log2(self.sets)

    @property
    def address_bits(self) -> int:
        return log2(self.memory_size)

    @property
    def tag_bits(self) -> int:
        return self.address_bits - self.index_bits - self.offset_bits

    @property
    def write_back(self) -> bool:
        return self.write_policy == "write-back"

    def split(self, address: int) -> tuple[int, int, int]:
        """The tag, the set index and the offset of an address."""
        offset = address & (self.block_size - 1)
        index = (address >> self.offset_bits) & (self.sets - 1)
        tag = address >> (self.offset_bits + self.index_bits)
        return tag, index, offset

    def block_address(self, tag: int, index: int) -> int:
        """The address of the first byte of the block with this tag in this set."""
        return ((tag << self.index_bits) | index) << self.offset_bits

    def describe(self) -> list[str]:
        """Three lines that say what this cache is."""
        if self.mapping == "direct":
            shape = f"direct-mapped: {self.sets} lines"
        elif self.mapping == "fully-associative":
            shape = f"fully associative: one set of {self.ways} lines"
        else:
            shape = f"{self.ways}-way set-associative: {self.sets} sets of {self.ways} lines"
        allocate = "write-allocate" if self.write_allocate else "no-write-allocate"
        return [
            f"Cache: {format_size(self.cache_size)}, {self.block_size}-byte blocks, {shape}",
            f"Policies: {self.replacement.upper()} replacement, {self.write_policy} with {allocate}",
            (
                f"Address: {self.address_bits} bits = tag {self.tag_bits} | index {self.index_bits}"
                f" | offset {self.offset_bits}, in a main memory of {format_size(self.memory_size)}"
            ),
        ]
