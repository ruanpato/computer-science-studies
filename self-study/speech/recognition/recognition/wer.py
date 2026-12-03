"""The word error rate, from the alignment of two sequences with the fewest edits.

A transcript is compared with what was said by aligning the two lists of words. Each reference word is hit,
substituted or deleted, and each word of the transcript that matches no reference word is inserted. With
S, D and I the numbers of substitutions, deletions and insertions and N the reference words,

    WER = (S + D + I) / N

The alignment is the one with the smallest S + D + I and, among those, the one with the most hits: the
total does not depend on that choice, but its split into S, D and I does.
"""

import math
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

HIT = "hit"
SUBSTITUTION = "substitution"
DELETION = "deletion"
INSERTION = "insertion"


@dataclass(frozen=True)
class Step:
    """One column of the alignment; the word of a side that takes no part in it is None."""

    kind: str
    reference: str | None
    hypothesis: str | None


@dataclass(frozen=True)
class Counts:
    """How many words were hit, substituted, deleted and inserted; counts of several texts add up."""

    hits: int = 0
    substitutions: int = 0
    deletions: int = 0
    insertions: int = 0

    def __add__(self, other: "Counts") -> "Counts":
        return Counts(
            self.hits + other.hits,
            self.substitutions + other.substitutions,
            self.deletions + other.deletions,
            self.insertions + other.insertions,
        )

    @property
    def reference(self) -> int:
        """The number of reference words: each is a hit, a substitution or a deletion."""
        return self.hits + self.substitutions + self.deletions

    @property
    def hypothesis(self) -> int:
        return self.hits + self.substitutions + self.insertions

    @property
    def errors(self) -> int:
        return self.substitutions + self.deletions + self.insertions

    @property
    def rate(self) -> float:
        """The error rate; with an empty reference it is 0 without insertions and infinite with them."""
        if self.reference:
            return self.errors / self.reference
        return math.inf if self.insertions else 0.0


def align(reference: Sequence[str], hypothesis: Sequence[str]) -> list[Step]:
    """The steps of the alignment, from the first word to the last.

    best[i][j] is (edits, -hits) for the first i reference words and the first j words of the transcript;
    tuples compare by edits first and then by hits. Time and memory are proportional to the product of the
    two lengths.
    """
    rows, columns = len(reference), len(hypothesis)
    best = [[(0, 0)] * (columns + 1) for _ in range(rows + 1)]
    for i in range(1, rows + 1):
        best[i][0] = (i, 0)
    for j in range(1, columns + 1):
        best[0][j] = (j, 0)
    for i in range(1, rows + 1):
        for j in range(1, columns + 1):
            edits, hits = best[i - 1][j - 1]
            same = reference[i - 1] == hypothesis[j - 1]
            diagonal = (edits, hits - 1) if same else (edits + 1, hits)
            up = (best[i - 1][j][0] + 1, best[i - 1][j][1])
            left = (best[i][j - 1][0] + 1, best[i][j - 1][1])
            best[i][j] = min(diagonal, up, left)

    steps = []
    i, j = rows, columns
    while i or j:
        here = best[i][j]
        if i and j:
            edits, hits = best[i - 1][j - 1]
            same = reference[i - 1] == hypothesis[j - 1]
            if here == ((edits, hits - 1) if same else (edits + 1, hits)):
                kind = HIT if same else SUBSTITUTION
                steps.append(Step(kind, reference[i - 1], hypothesis[j - 1]))
                i, j = i - 1, j - 1
                continue
        if i and here == (best[i - 1][j][0] + 1, best[i - 1][j][1]):
            steps.append(Step(DELETION, reference[i - 1], None))
            i -= 1
        else:
            steps.append(Step(INSERTION, None, hypothesis[j - 1]))
            j -= 1
    steps.reverse()
    return steps


def count(steps: Iterable[Step]) -> Counts:
    found = Counter(step.kind for step in steps)
    return Counts(found[HIT], found[SUBSTITUTION], found[DELETION], found[INSERTION])


def compare(reference: str, hypothesis: str) -> Counts:
    """The counts of two texts, split into words at white space and compared as they are written."""
    return count(align(reference.split(), hypothesis.split()))


def total(counts: Iterable[Counts]) -> Counts:
    """The counts of a collection: its rate weighs each text by its length, unlike a mean of rates."""
    return sum(counts, Counts())


def show(steps: Sequence[Step]) -> list[str]:
    """The alignment in three lines: the reference, the transcript and S, D or I under each error."""
    marks = {HIT: "", SUBSTITUTION: "S", DELETION: "D", INSERTION: "I"}
    lines = ["ref:", "hyp:", "    "]
    for step in steps:
        reference = step.reference if step.reference is not None else "*"
        hypothesis = step.hypothesis if step.hypothesis is not None else "*"
        width = max(len(reference), len(hypothesis))
        for k, text in enumerate((reference, hypothesis, marks[step.kind])):
            lines[k] += f" {text:<{width}}"
    return [line.rstrip() for line in lines]
