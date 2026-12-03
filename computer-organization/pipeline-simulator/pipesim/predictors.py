"""Branch predictors: what each one guesses for a conditional branch, and how it learns.

A static predictor always gives the same answer for a branch. A dynamic one keeps a table of counters
indexed by the low bits of the address of the branch, so two branches whose addresses differ by the
size of the table share a counter.
"""

from __future__ import annotations


class Predictor:
    """Guesses that no branch is taken, and learns nothing. The other predictors start from it."""

    name = "not-taken"
    meaning = "never taken"

    def predict(self, pc: int, target: int) -> bool:
        return False

    def update(self, pc: int, taken: bool) -> None:
        """Tells the predictor what the branch at `pc` did."""


class Taken(Predictor):
    name = "taken"
    meaning = "always taken"

    def predict(self, pc: int, target: int) -> bool:
        return True


class BackwardTaken(Predictor):
    """A branch back closes a loop and is usually taken; a branch forward skips something."""

    name = "backward"
    meaning = "taken when it goes back, not taken when it goes forward"

    def predict(self, pc: int, target: int) -> bool:
        return target < pc


class Counters(Predictor):
    """One saturating counter of `bits` bits per entry; the upper half of its values means taken.

    A counter starts at the highest value that still says not taken, which is what a machine without
    a predictor does: 0 with one bit and 1 with two.
    """

    bits = 1

    def __init__(self, entries: int = 64) -> None:
        if entries < 1 or entries & (entries - 1):
            raise ValueError(f"a table has a power of two of entries, such as 64, not {entries}")
        self.entries = entries
        self.highest = (1 << self.bits) - 1
        self.threshold = 1 << (self.bits - 1)
        self.table = [self.threshold - 1] * entries

    def index(self, pc: int) -> int:
        return pc >> 2 & (self.entries - 1)

    def predict(self, pc: int, target: int) -> bool:
        return self.table[self.index(pc)] >= self.threshold

    def update(self, pc: int, taken: bool) -> None:
        index = self.index(pc)
        value = self.table[index] + (1 if taken else -1)
        self.table[index] = min(self.highest, max(0, value))


class OneBit(Counters):
    name = "one-bit"
    meaning = "what the branch did last time"
    bits = 1


class TwoBit(Counters):
    name = "two-bit"
    meaning = "a count from 0 to 3, so one odd outcome does not change a firm guess"
    bits = 2


PREDICTORS = {kind.name: kind for kind in (Predictor, Taken, BackwardTaken, OneBit, TwoBit)}


def make_predictor(name: str, entries: int = 64) -> Predictor:
    if name not in PREDICTORS:
        raise ValueError(f"unknown predictor {name!r}; use one of {', '.join(PREDICTORS)}")
    kind = PREDICTORS[name]
    return kind(entries) if issubclass(kind, Counters) else kind()


class TargetBuffer:
    """Remembers where the jumps and taken branches went, by the address of the instruction.

    The fetch stage looks an address up before it knows which instruction is there; the whole address
    is compared, so an answer is always about the same instruction.
    """

    def __init__(self, entries: int) -> None:
        if entries < 0 or entries & (entries - 1):
            raise ValueError(
                f"a branch target buffer has a power of two of entries, or 0, not {entries}"
            )
        self.entries = entries
        self._table: dict[int, tuple[int, int, bool]] = {}

    def lookup(self, pc: int) -> tuple[int, bool] | None:
        """The last target of the instruction at `pc`, and whether it is a conditional branch."""
        if not self.entries:
            return None
        entry = self._table.get(pc >> 2 & (self.entries - 1))
        return entry[1:] if entry and entry[0] == pc else None

    def update(self, pc: int, target: int, conditional: bool) -> None:
        if self.entries:
            self._table[pc >> 2 & (self.entries - 1)] = (pc, target, conditional)
