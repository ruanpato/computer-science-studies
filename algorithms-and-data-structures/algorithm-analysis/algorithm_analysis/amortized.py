"""A dynamic array that counts its writes, and the three ways to add them up: the aggregate, the accounting and the
potential method."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

CHARGE = 3  # what each append pays in the accounting method

Growth = Callable[[int], int]


def doubling(capacity: int) -> int:
    return max(1, 2 * capacity)


def by_factor(factor: float) -> Growth:
    """At least one more place, and `factor` times as many."""
    return lambda capacity: max(capacity + 1, math.floor(capacity * factor))


def by_step(step: int) -> Growth:
    return lambda capacity: capacity + step


class DynamicArray:
    """An array of fixed capacity that is copied to a larger one when it is full. `append` and `pop` return what they
    cost: one for each item written, be it new or copied. With `shrink_at`, the capacity falls to a half when only one
    item in `shrink_at` places is left."""

    def __init__(self, grow: Growth = doubling, shrink_at: int | None = None) -> None:
        self._slots: list[Any] = []
        self._grow = grow
        self._shrink_at = shrink_at
        self.size = 0

    @property
    def capacity(self) -> int:
        return len(self._slots)

    def __getitem__(self, index: int) -> Any:
        if not 0 <= index < self.size:
            raise IndexError(index)
        return self._slots[index]

    def _move(self, capacity: int) -> int:
        slots: list[Any] = [None] * capacity
        for index in range(self.size):
            slots[index] = self._slots[index]
        self._slots = slots
        return self.size

    def append(self, item: Any) -> int:
        copies = self._move(self._grow(self.capacity)) if self.full else 0
        self._slots[self.size] = item
        self.size += 1
        return copies + 1

    @property
    def full(self) -> bool:
        return self.size == self.capacity

    def pop(self) -> int:
        """Takes the last item out, for a cost of 1 and the copies of the items that stay."""
        if not self.size:
            raise IndexError("the array is empty")
        self.size -= 1
        self._slots[self.size] = None
        if self._shrink_at and self.size * self._shrink_at <= self.capacity:
            return 1 + self._move(self.capacity // 2)
        return 1


def potential(array: DynamicArray) -> float:
    """2 size - capacity from half full on, and capacity / 2 - size below that: 0 when it is half full, and as much as
    the items to copy when it is full or when only a quarter is."""
    if 2 * array.size >= array.capacity:
        return 2 * array.size - array.capacity
    return array.capacity / 2 - array.size


@dataclass(frozen=True)
class Step:
    """One append, as each method sees it."""

    number: int
    cost: int
    capacity: int
    total: int  # aggregate: what the appends cost up to here
    credit: int  # accounting: what they paid and did not spend
    potential: float  # potential: 2 size - capacity after the append
    amortized: float  # the cost plus the change of the potential


def appends(count: int, grow: Growth = doubling) -> list[Step]:
    array = DynamicArray(grow)
    steps: list[Step] = []
    total, before = 0, 0.0
    for number in range(1, count + 1):
        cost = array.append(number)
        total += cost
        after = potential(array)
        steps.append(
            Step(
                number,
                cost,
                array.capacity,
                total,
                CHARGE * number - total,
                after,
                cost + after - before,
            )
        )
        before = after
    return steps


def total_solved(count: int) -> int:
    """n writes, and the copies 1 + 2 + 4 + ... of the doublings before n."""
    return count + 2 ** (count - 1).bit_length() - 1 if count else 0


def step_total_solved(count: int, step: int) -> int:
    """The same for an array that grows by `step` places: copies of step, 2 step, 3 step, ... items."""
    moves = (count - 1) // step if count else 0
    return count + step * moves * (moves + 1) // 2
