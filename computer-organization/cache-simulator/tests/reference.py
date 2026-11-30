"""A second, simpler model of the cache, kept apart from cachesim, for the comparison tests.

Each set is a Python list of block numbers. For LRU, MRU and LFU the list is in order of use, the
block used last at the end; for FIFO it is in order of arrival; for random it is in order of way,
and a new block takes the place of the victim. It counts hits, block reads, write-backs and writes
sent to memory, and nothing else.
"""

from __future__ import annotations

import random


class ListCache:
    def __init__(
        self,
        cache_size: int,
        block_size: int,
        ways: int,
        policy: str = "lru",
        write_back: bool = True,
        write_allocate: bool = True,
        seed: int = 1,
    ) -> None:
        self.block_size = block_size
        self.ways = ways
        self.num_sets = cache_size // block_size // ways
        self.policy = policy
        self.write_back = write_back
        self.write_allocate = write_allocate
        self.random = random.Random(seed)
        self.sets: list[list[int]] = [[] for _ in range(self.num_sets)]
        self.uses: dict[int, int] = {}
        self.dirty: set[int] = set()
        self.hits = 0
        self.block_reads = 0
        self.write_backs = 0
        self.memory_writes = 0

    def access(self, kind: str, address: int) -> bool:
        """Serves one access and tells whether it hit."""
        block = address // self.block_size
        blocks = self.sets[block % self.num_sets]
        if block in blocks:
            self.hits += 1
            if self.policy in ("lru", "mru", "lfu"):
                blocks.remove(block)
                blocks.append(block)
            self.uses[block] += 1
            self._write(kind, block)
            return True
        if kind == "W" and not self.write_allocate:
            self.memory_writes += 1
            return False
        if len(blocks) < self.ways:
            blocks.append(block)
        else:
            victim = self._victim(blocks)
            if victim in self.dirty:
                self.dirty.remove(victim)
                self.write_backs += 1
            if self.policy == "random":
                blocks[blocks.index(victim)] = block
            else:
                blocks.remove(victim)
                blocks.append(block)
        self.uses[block] = 1
        self.block_reads += 1
        self._write(kind, block)
        return False

    def _victim(self, blocks: list[int]) -> int:
        if self.policy in ("lru", "fifo"):
            return blocks[0]
        if self.policy == "mru":
            return blocks[-1]
        if self.policy == "lfu":
            return min(blocks, key=lambda b: self.uses[b])  # the first of equals is the oldest
        return blocks[self.random.randrange(len(blocks))]

    def _write(self, kind: str, block: int) -> None:
        if kind != "W":
            return
        if self.write_back:
            self.dirty.add(block)
        else:
            self.memory_writes += 1
