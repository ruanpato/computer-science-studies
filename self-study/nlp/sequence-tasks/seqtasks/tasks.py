"""Three tasks whose answers are known: copy a word, write it backwards, and add two numbers.

copy     b a c > b a c .
reverse  b a c > c a b .
add      3 8 + 4 5 = 3 8 0 .      38 + 45 = 083, written from the units on, the order in which the carries appear

An example of length n has n letters, or two numbers of n digits. The model reads it up to the sign that asks for the answer
(> or =) and is trained on the answer alone, because what comes before is random and nobody could predict it.
"""

from collections.abc import Callable
from dataclasses import dataclass, replace

import torch
from torch import Tensor
from transformer.training import Batch, Draw

IGNORED = -100  # a target that is not part of the loss
# One input in eight is never trained on. Which ones depends on the input alone, so that every model is tested on inputs
# that no model has seen.
TEST_SHARE = 8
MIX, PRIME = 48_271, 2_147_483_647


@dataclass(frozen=True)
class Task:
    name: str
    symbols: str  # the vocabulary: the id of a symbol is its place here
    letters: int  # how many of the first symbols an input is made of
    inputs: int  # how many sequences of n letters there are in an input of length n
    train: tuple[int, int]  # the shortest and the longest length of the training
    longer: int  # the longest length of the tests
    solve: Callable[[Tensor], Tensor]  # inputs (count, inputs, n) to whole rows of ids

    @property
    def asks(self) -> int:
        """The id of the sign after which the answer begins."""
        return self.symbols.index(">" if self.inputs == 1 else "=")

    @property
    def stop(self) -> int:
        return self.symbols.index(".")

    @property
    def context(self) -> int:
        """The number of ids of the longest example, without the last one, which the model does not read."""
        return self.solve(torch.zeros(1, self.inputs, self.longer).long()).shape[1] - 1

    def encode(self, text: str) -> list[int]:
        return [self.symbols.index(symbol) for symbol in text if symbol != " "]

    def decode(self, ids: list[int]) -> str:
        return "".join(self.symbols[i] for i in ids)


LETTERS = "abcdefghijklmnopqrstuvwxyz>."
DIGITS = "0123456789+=."


def sign(symbols: str, symbol: str, count: int) -> Tensor:
    return torch.full((count, 1), symbols.index(symbol))


def copied(inputs: Tensor) -> Tensor:
    word, count = inputs[:, 0], len(inputs)
    parts = (word, sign(LETTERS, ">", count), word, sign(LETTERS, ".", count))
    return torch.cat(parts, dim=1)


def reversed_(inputs: Tensor) -> Tensor:
    word, count = inputs[:, 0], len(inputs)
    parts = (word, sign(LETTERS, ">", count), word.flip(1), sign(LETTERS, ".", count))
    return torch.cat(parts, dim=1)


def added(inputs: Tensor) -> Tensor:
    """The sum of each pair of numbers, digit by digit with a carry, as on paper. The answer has one digit more."""
    count, _, n = inputs.shape
    carry = torch.zeros(count, dtype=torch.long)
    digits = []
    for place in reversed(range(n)):
        total = inputs[:, 0, place] + inputs[:, 1, place] + carry
        digits.append(total % 10)
        carry = total // 10
    answer = torch.stack([*digits, carry], dim=1)
    parts = (
        *(inputs[:, 0], sign(DIGITS, "+", count), inputs[:, 1]),
        *(sign(DIGITS, "=", count), answer, sign(DIGITS, ".", count)),
    )
    return torch.cat(parts, dim=1)


TASKS = {
    task.name: task
    for task in (
        Task("copy", LETTERS, 26, 1, (2, 8), 12, copied),
        Task("reverse", LETTERS, 26, 1, (2, 8), 12, reversed_),
        Task("add", DIGITS, 10, 2, (1, 3), 5, added),
    )
}

# The same tasks with shorter inputs, which are learned in seconds: for the demo and for the tests.
SMALL = {
    "copy": replace(TASKS["copy"], train=(2, 5), longer=7),
    "reverse": replace(TASKS["reverse"], train=(2, 5), longer=7),
    "add": replace(TASKS["add"], train=(1, 2), longer=3),
}


def for_testing(inputs: Tensor) -> Tensor:
    """Whether each input (count, inputs, n) belongs to the tests: a hash of its letters, spread over the integers."""
    mixed = torch.full((len(inputs),), 1 + inputs.shape[2], dtype=torch.long)
    for letters in inputs.flatten(1).T:
        mixed = (mixed * MIX + letters + 1) % PRIME
    return mixed * MIX % PRIME % TEST_SHARE == 0


def sample(
    task: Task, length: int, count: int, generator: torch.Generator, testing: bool
) -> Tensor:
    """Rows of examples of one length, all of the training or all of the tests."""
    found: list[Tensor] = []
    missing = count
    while missing > 0:
        drawn = torch.randint(
            task.letters,
            (2 * missing * (TEST_SHARE if testing else 1) + 8, task.inputs, length),
            generator=generator,
        )
        kept = drawn[for_testing(drawn) == testing][:missing]
        found.append(kept)
        missing -= len(kept)
    return task.solve(torch.cat(found))


def targets_of(task: Task, rows: Tensor) -> Batch:
    """The ids that the model reads and what it must answer: nothing up to the question, then each next id."""
    ids, targets = rows[:, :-1], rows[:, 1:].clone()
    targets[(ids == task.asks).cumsum(dim=1) == 0] = IGNORED
    return ids, targets


def batches(task: Task, batch: int) -> Draw:
    """Batches with examples of every length of the training, in equal shares on average. The short ones are filled up with
    the last sign and have no target there."""
    shortest, longest = task.train

    def draw(generator: torch.Generator) -> Batch:
        lengths = torch.randint(shortest, longest + 1, (batch,), generator=generator)
        parts = [
            targets_of(task, sample(task, length, count, generator, testing=False))
            for length, count in enumerate(torch.bincount(lengths).tolist())
            if count
        ]
        width = max(ids.shape[1] for ids, _ in parts)
        ids = torch.full((batch, width), task.stop)
        targets = torch.full((batch, width), IGNORED)
        row = 0
        for some, answers in parts:
            ids[row : row + len(some), : some.shape[1]] = some
            targets[row : row + len(some), : some.shape[1]] = answers
            row += len(some)
        return ids, targets

    return draw
