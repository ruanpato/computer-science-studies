"""A set of word vectors: the text format they are saved in, the neighbours of a word and the analogies."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np


class UnknownWord(ValueError):
    def __init__(self, word: str) -> None:
        super().__init__(f"'{word}' is not one of the words that have a vector")
        self.word = word


@dataclass
class Vectors:
    """The vector of each word, in the rows of `matrix`. `unit` has the same rows with length 1, so that a product with
    it gives cosines."""

    words: tuple[str, ...]
    matrix: np.ndarray
    index: dict[str, int] = field(init=False, repr=False)
    unit: np.ndarray = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if len(self.words) != len(self.matrix):
            raise ValueError(
                f"{len(self.words)} words and {len(self.matrix)} vectors do not match"
            )
        self.index = {word: i for i, word in enumerate(self.words)}
        if len(self.index) != len(self.words):
            raise ValueError("a word appears twice")
        length = np.linalg.norm(self.matrix, axis=1, keepdims=True)
        self.unit = self.matrix / np.where(length > 0, length, 1)

    def __len__(self) -> int:
        return len(self.words)

    def __contains__(self, word: str) -> bool:
        return word in self.index

    def number(self, word: str) -> int:
        if word not in self.index:
            raise UnknownWord(word)
        return self.index[word]

    def __getitem__(self, word: str) -> np.ndarray:
        return self.matrix[self.number(word)]

    def similarity(self, one: str, other: str) -> float:
        """The cosine of the angle between the vectors of two words."""
        return float(self.unit[self.number(one)] @ self.unit[self.number(other)])

    def _closest(
        self, query: np.ndarray, excluded: Sequence[int], top: int
    ) -> list[tuple[str, float]]:
        scores = self.unit @ query
        scores[list(excluded)] = -np.inf
        top = min(top, len(self) - len(set(excluded)))
        best = np.argpartition(-scores, range(top))[:top] if top > 0 else []
        return [(self.words[i], float(scores[i])) for i in best]

    def neighbours(self, word: str, top: int = 10) -> list[tuple[str, float]]:
        """The words with the largest cosine to `word`, without the word itself."""
        number = self.number(word)
        return self._closest(self.unit[number], [number], top)

    def analogy(self, a: str, b: str, c: str, top: int = 5) -> list[tuple[str, float]]:
        """The words that are to `c` as `b` is to `a`: the largest cosines to b - a + c, where the three have length 1.
        The three words themselves are not candidates."""
        i, j, k = (self.number(word) for word in (a, b, c))
        query = self.unit[j] - self.unit[i] + self.unit[k]
        length = float(np.linalg.norm(query))
        return self._closest(query / length if length > 0 else query, [i, j, k], top)

    def save(self, path: Path) -> None:
        """Writes the text format of word2vec: a line with the number of words and the number of dimensions, and a line
        per word with the word and its numbers, all separated by one space, in UTF-8. Nine significant digits bring
        each 32-bit number back exactly."""
        rows = np.asarray(self.matrix, dtype=np.float32)
        numbers = " ".join(["%.9g"] * rows.shape[1])
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as file:
            file.write(f"{len(self)} {rows.shape[1]}\n")
            file.writelines(
                f"{word} {numbers % tuple(row.tolist())}\n"
                for word, row in zip(self.words, rows, strict=True)
            )

    @classmethod
    def load(cls, path: Path) -> "Vectors":
        """Reads what `save` writes, and says which line is wrong when one is."""
        with open(path, encoding="utf-8", newline="\n") as file:
            header = file.readline().split()
            if len(header) != 2 or not all(part.isdecimal() for part in header):
                raise ValueError(
                    f"{path.name}:1: expected the number of words and the number of dimensions"
                )
            count, size = int(header[0]), int(header[1])
            words, matrix = [], np.empty((count, size), dtype=np.float32)
            for number, line in enumerate(file, 2):
                word, *numbers = line.rstrip("\n").split(" ")
                if len(numbers) != size or len(words) == count:
                    raise ValueError(
                        f"{path.name}:{number}: expected {count} lines with a word and {size} numbers"
                    )
                matrix[len(words)] = numbers
                words.append(word)
        if len(words) != count:
            raise ValueError(
                f"{path.name}: the first line says {count} words, and there are {len(words)}"
            )
        return cls(tuple(words), matrix)
