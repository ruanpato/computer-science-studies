"""Every outcome of a small randomised run, with its probability.

A run that asks for whole numbers with randrange is a walk down a tree: each question is a node, and each answer a
branch. Replaying the run once for each leaf gives the exact law of the result, and a proof by cases for that size, in
the place of a simulation.
"""

from collections import Counter
from collections.abc import Callable, Hashable, Iterator
from fractions import Fraction


class Script:
    """Stands for random.Random: answers the first questions from a list, and the others with 0."""

    def __init__(self, answers: list[int]) -> None:
        self.answers = answers
        self.sizes: list[int] = []

    def randrange(self, start: int, stop: int | None = None) -> int:
        low, high = (0, start) if stop is None else (start, stop)
        if high <= low:
            raise ValueError("the range is empty")
        if len(self.sizes) == len(self.answers):
            self.answers.append(0)
        self.sizes.append(high - low)
        return low + self.answers[len(self.sizes) - 1]


def outcomes[T](run: Callable[[Script], T]) -> Iterator[tuple[Fraction, T]]:
    """The probability and the result of each way that the run can go."""
    answers: list[int] = []
    while True:
        script = Script(answers)
        result = run(script)
        probability = Fraction(1)
        for size in script.sizes:
            probability /= size
        yield probability, result
        # The next leaf: the last question that still has an answer to try.
        while answers and answers[-1] + 1 == script.sizes[len(answers) - 1]:
            answers.pop()
        if not answers:
            return
        answers[-1] += 1


def law[T: Hashable](run: Callable[[Script], T]) -> dict[T, Fraction]:
    """The exact probability of each result."""
    total: Counter[T] = Counter()
    for probability, result in outcomes(run):
        total[result] += probability
    return dict(total)
