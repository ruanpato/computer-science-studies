"""Replacement policies: which line of a full set leaves when a new block comes in.

Each line keeps three numbers, set by the cache: `loaded_at`, the clock of the access that brought its
block in; `last_used`, the clock of its latest access; and `uses`, how many accesses it served since it
came in. A policy chooses the victim from them and shows one counter per line.
"""

from __future__ import annotations

import random
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

    from cachesim.cache import Line


def _ranks(lines: Sequence[Line], key: str) -> list[int | None]:
    """The rank of each valid line by `key`, from the largest value (rank 0) down."""
    order = sorted(
        (i for i, line in enumerate(lines) if line.valid),
        key=lambda i: getattr(lines[i], key),
        reverse=True,
    )
    ranks: list[int | None] = [None] * len(lines)
    for rank, i in enumerate(order):
        ranks[i] = rank
    return ranks


class Policy:
    """The base of the policies. `victim` is only called on a set whose lines are all valid."""

    name = ""
    counter = "-"
    meaning = ""

    def victim(self, lines: Sequence[Line]) -> int:
        raise NotImplementedError

    def counters(self, lines: Sequence[Line]) -> list[int | None]:
        return [None] * len(lines)


class LeastRecentlyUsed(Policy):
    name = "lru"
    counter = "age"
    meaning = "age 0 is the line used last; the oldest leaves first"

    def victim(self, lines: Sequence[Line]) -> int:
        return min(range(len(lines)), key=lambda i: lines[i].last_used)

    def counters(self, lines: Sequence[Line]) -> list[int | None]:
        return _ranks(lines, "last_used")


class MostRecentlyUsed(LeastRecentlyUsed):
    name = "mru"
    meaning = "age 0 is the line used last, and it leaves first"

    def victim(self, lines: Sequence[Line]) -> int:
        return max(range(len(lines)), key=lambda i: lines[i].last_used)


class FirstInFirstOut(Policy):
    name = "fifo"
    counter = "arrival"
    meaning = "arrival 0 is the block that came in last; the earliest leaves first"

    def victim(self, lines: Sequence[Line]) -> int:
        return min(range(len(lines)), key=lambda i: lines[i].loaded_at)

    def counters(self, lines: Sequence[Line]) -> list[int | None]:
        return _ranks(lines, "loaded_at")


class LeastFrequentlyUsed(Policy):
    name = "lfu"
    counter = "uses"
    meaning = "accesses since the block came in; the fewest leave first, the oldest among equals"

    def victim(self, lines: Sequence[Line]) -> int:
        return min(range(len(lines)), key=lambda i: (lines[i].uses, lines[i].last_used))

    def counters(self, lines: Sequence[Line]) -> list[int | None]:
        return [line.uses if line.valid else None for line in lines]


class RandomChoice(Policy):
    name = "random"
    meaning = "any line may leave; the choice comes from a generator seeded with --seed"

    def __init__(self, seed: int) -> None:
        self.random = random.Random(seed)

    def victim(self, lines: Sequence[Line]) -> int:
        return self.random.randrange(len(lines))


def make_policy(name: str, seed: int = 1) -> Policy:
    """The policy called `name`: lru, fifo, mru, lfu or random."""
    if name == "random":
        return RandomChoice(seed)
    policies = {
        "lru": LeastRecentlyUsed,
        "mru": MostRecentlyUsed,
        "fifo": FirstInFirstOut,
        "lfu": LeastFrequentlyUsed,
    }
    return policies[name]()
