"""Main memory: an array of bytes, read and written by the cache one block at a time."""

from __future__ import annotations

from cachesim.config import format_size


class AddressError(ValueError):
    """An access that the memory or the cache cannot serve."""


class MainMemory:
    """Byte-addressed main memory of `size` bytes, split into blocks of `block_size` bytes.

    Every byte starts at zero. Only the blocks that were written are stored, so a memory as large as
    a 32-bit address space costs nothing until it is used.
    """

    def __init__(self, size: int, block_size: int) -> None:
        self.size = size
        self.block_size = block_size
        self._blocks: dict[int, bytearray] = {}

    def check(self, address: int, size: int = 1) -> None:
        """Raises AddressError when the bytes from `address` on do not all fit in the memory."""
        if address < 0 or address + size > self.size:
            raise AddressError(
                f"the access of {size} bytes at 0x{address:x} falls outside the main memory "
                f"of {format_size(self.size)}; use --memory-size to make it larger"
            )

    def read_block(self, number: int) -> bytearray:
        """A copy of block `number`, the block that holds the bytes from number * block_size on."""
        self.check(number * self.block_size, self.block_size)
        return bytearray(self._blocks.get(number, bytes(self.block_size)))

    def write_block(self, number: int, data: bytes) -> None:
        self.check(number * self.block_size, self.block_size)
        if len(data) != self.block_size:
            raise ValueError(f"a block has {self.block_size} bytes, not {len(data)}")
        self._blocks[number] = bytearray(data)

    def peek(self, address: int, size: int) -> bytes:
        """The bytes from `address` on, as they are in memory now, whatever the cache holds."""
        self.check(address, size)
        out = bytearray()
        for byte_address in range(address, address + size):
            block = self._blocks.get(byte_address // self.block_size)
            out.append(block[byte_address % self.block_size] if block else 0)
        return bytes(out)

    def poke(self, address: int, data: bytes) -> None:
        """Writes bytes straight into memory, for example to load a program before a run."""
        self.check(address, len(data))
        for i, value in enumerate(data):
            number, offset = divmod(address + i, self.block_size)
            block = self._blocks.setdefault(number, bytearray(self.block_size))
            block[offset] = value
