"""The memory that the pipeline sees: an instruction side and a data side, each with a cache or not.

The caches are the ones of the cache simulator of this repository, `cachesim`, one for each side in
front of the same main memory. Every access returns its bytes and how many cycles it makes the
pipeline wait.
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import cachesim  # noqa: F401  installed, or next to this package in the repository
except ModuleNotFoundError:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cache-simulator"))

from cachesim import Cache, CacheConfig, MainMemory

from pipesim.image import TEXT_START, Image

DATA_START = 0x10000000
DATA_END = 0x80000000
MEMORY_SIZE = 1 << 32
DEFAULT_PENALTY = 10


class ProgramError(Exception):
    """Something a program did that a machine cannot do, such as a load from outside its memory."""


def check_access(address: int, size: int, what: str) -> None:
    if address % size:
        raise ProgramError(
            f"a {what} of {size} bytes at 0x{address:08x}, which is not a multiple of {size}"
        )
    if not DATA_START <= address < DATA_END:
        raise ProgramError(
            f"a {what} at 0x{address:08x}; a program may use the addresses from "
            f"0x{DATA_START:08x} to 0x{DATA_END - 1:08x}"
        )


class MemorySystem:
    """Main memory with the program in it, and the caches in front of it.

    A miss costs `penalty` cycles, the time to bring the block. What leaves the cache, a dirty block
    or a word written through, goes to a write buffer that never fills and costs nothing.
    """

    def __init__(
        self,
        image: Image,
        icache: CacheConfig | None = None,
        dcache: CacheConfig | None = None,
        penalty: int = DEFAULT_PENALTY,
    ) -> None:
        configs = [config for config in (icache, dcache) if config]
        block_size = configs[0].block_size if configs else 16
        if any(config.block_size != block_size for config in configs):
            raise ValueError(
                "the two caches share the main memory, so they need the same block size"
            )
        self.image = image
        self.penalty = penalty
        self.main = MainMemory(MEMORY_SIZE, block_size)
        for address, word in image.segments():
            if word:
                self.main.poke(address, word.to_bytes(4, "little"))
        self.icache = Cache(icache, self.main) if icache else None
        self.dcache = Cache(dcache, self.main) if dcache else None
        self.reads = 0
        self.writes = 0
        self._written: set[int] = set()

    def fetch(self, address: int) -> tuple[int | None, int]:
        """The instruction word at `address` and the wait; None outside the program."""
        image = self.image
        if address % 4 or not TEXT_START <= address < image.text_end:
            return None, 0
        if self.icache is None:
            return image.text[(address - TEXT_START) // 4], 0
        result = self.icache.access("I", address, 4)
        return int.from_bytes(result.data, "little"), 0 if result.hit else self.penalty

    def read(self, address: int, size: int) -> tuple[bytes, int]:
        check_access(address, size, "load")
        self.reads += 1
        if self.dcache is None:
            return self.main.peek(address, size), 0
        result = self.dcache.access("R", address, size)
        return result.data, 0 if result.hit else self.penalty

    def write(self, address: int, data: bytes) -> int:
        check_access(address, len(data), "store")
        self.writes += 1
        self._written.add(address & ~3)
        if self.dcache is None:
            self.main.poke(address, data)
            return 0
        result = self.dcache.write(address, data)
        # A write miss that brings no block in goes straight to the write buffer.
        return 0 if result.hit or result.way is None else self.penalty

    def settle(self) -> None:
        """Writes the dirty lines back, so that main memory holds what the program left."""
        if self.dcache is not None:
            self.dcache.flush()

    def contents(self) -> dict[int, int]:
        """The words of data that are not zero, by address, in main memory. Call `settle` before it."""
        words = {}
        for address in self.image.data.keys() | self._written:
            word = int.from_bytes(self.main.peek(address, 4), "little")
            if word:
                words[address] = word
        return words
