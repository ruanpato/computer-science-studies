"""How good the vectors are: the share of the analogies of a file that they solve, beside a baseline that does not look
at the relation, and how far apart known groups of words are."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import permutations
from pathlib import Path

import numpy as np

from wordvec.vectors import Vectors

Pair = tuple[str, str]
Question = tuple[str, str, str, str]


def read_relations(path: Path) -> dict[str, list[Pair]]:
    """Lines of two words, under lines ": name of the relation"; blank lines and lines starting with # are skipped."""
    relations: dict[str, list[Pair]] = {}
    name = ""
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith(":"):
            name = line[1:].strip()
            relations[name] = []
            continue
        parts = line.split()
        if len(parts) != 2 or not name:
            raise ValueError(
                f"{path.name}:{number}: expected two words, after a line ': relation'"
            )
        relations[name].append((parts[0], parts[1]))
    return relations


def questions(pairs: Sequence[Pair]) -> list[Question]:
    """a is to b as c is to d, for every ordered couple of different pairs."""
    return [(a, b, c, d) for (a, b), (c, d) in permutations(pairs, 2)]


@dataclass(frozen=True)
class Score:
    """The questions of a relation whose four words have vectors, and how many are solved."""

    relation: str
    asked: int
    total: int
    solved: int
    within: int  # the answer is one of the first five words
    baseline: int  # solved by the word closest to c, whatever a and b are

    @property
    def accuracy(self) -> float:
        return self.solved / self.asked if self.asked else 0.0


def rank_of_answer(
    unit: np.ndarray, query: np.ndarray, asked: np.ndarray, answer: np.ndarray
) -> np.ndarray:
    """How many words come before the answer of each question, with the words of the question out of the race."""
    scores = query @ unit.T
    scores[np.arange(len(asked))[:, np.newaxis], asked] = -np.inf
    own = scores[np.arange(len(answer)), answer]
    return (scores > own[:, np.newaxis]).sum(axis=1)


def solve(
    vectors: Vectors, relations: dict[str, list[Pair]], batch: int = 256
) -> list[Score]:
    """Every question of every relation, in batches."""
    scores = []
    for name, pairs in relations.items():
        every = questions(pairs)
        known = [q for q in every if all(word in vectors for word in q)]
        solved = within = baseline = 0
        for first in range(0, len(known), batch):
            numbers = np.array(
                [[vectors.index[w] for w in q] for q in known[first : first + batch]]
            )
            a, b, c = (vectors.unit[numbers[:, i]] for i in range(3))
            rank = rank_of_answer(
                vectors.unit, b - a + c, numbers[:, :3], numbers[:, 3]
            )
            solved += int((rank == 0).sum())
            within += int((rank < 5).sum())
            blind = rank_of_answer(vectors.unit, c, numbers[:, :3], numbers[:, 3])
            baseline += int((blind == 0).sum())
        scores.append(Score(name, len(known), len(every), solved, within, baseline))
    return scores


def total(scores: Iterable[Score]) -> Score:
    scores = list(scores)
    return Score(
        "all",
        *(
            sum(getattr(score, name) for score in scores)
            for name in ("asked", "total", "solved", "within", "baseline")
        ),
    )


def group_cosines(
    vectors: Vectors, groups: dict[str, Sequence[str]]
) -> tuple[float, float]:
    """The mean cosine between two words of the same group, and between two words of different groups."""
    words = [(name, word) for name, group in groups.items() for word in group]
    unit = vectors.unit[[vectors.number(word) for _, word in words]]
    cosines = unit @ unit.T
    names = np.array([name for name, _ in words])
    same = names[:, np.newaxis] == names
    off = ~np.eye(len(words), dtype=bool)
    return float(cosines[same & off].mean()), float(cosines[~same].mean())


def purity(vectors: Vectors, groups: dict[str, Sequence[str]]) -> float:
    """The share of the words whose nearest neighbour, among the words of the groups, is of their own group."""
    words = [(name, word) for name, group in groups.items() for word in group]
    unit = vectors.unit[[vectors.number(word) for _, word in words]]
    cosines = unit @ unit.T
    np.fill_diagonal(cosines, -np.inf)
    nearest = cosines.argmax(axis=1)
    return float(np.mean([words[i][0] == words[j][0] for i, j in enumerate(nearest)]))


def chance_purity(groups: dict[str, Sequence[str]]) -> float:
    """The purity to expect from vectors that know nothing: the chance that another word is of the same group."""
    sizes = np.array([len(group) for group in groups.values()])
    return float((sizes * (sizes - 1)).sum() / (sizes.sum() * (sizes.sum() - 1)))
