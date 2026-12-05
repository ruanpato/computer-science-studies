"""Two ways of turning a passage into one vector of length 1: the mean of the vectors of its words, and a pre-trained model
that reads the whole sentence."""

import math
from collections import Counter
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Protocol

import numpy as np
from wordvec.corpora import words_of
from wordvec.vectors import Vectors

from dense.tokens import Subwords, padded


class Embedder(Protocol):
    name: str

    def embed(self, texts: Sequence[str]) -> np.ndarray:
        """One row of length 1 for each text, or of zeros when nothing of the text is known."""
        ...


def unit(rows: np.ndarray) -> np.ndarray:
    """The rows divided by their lengths. A row of zeros stays as it is, and its cosine to anything is 0."""
    lengths = np.linalg.norm(rows, axis=-1, keepdims=True)
    return rows / np.where(lengths > 0, lengths, 1)


class WordMean:
    """The mean of the vectors of the words of a text. The order of the words and the words without a vector do not count.

    With `idf`, each word weighs ln((N + 1) / (df + 1)), where df of the N passages have it: "de" is in nearly all of them
    and nearly disappears.
    """

    def __init__(self, vectors: Vectors, passages: Iterable[str] | None = None) -> None:
        self.vectors = vectors
        self.name = "mean of word vectors"
        self.weights = np.ones(len(vectors))
        if passages is not None:
            self.name += ", idf"
            count, found = 0, Counter[int]()
            for text in passages:
                count += 1
                found.update(set(self.numbers(text)))
            df = np.zeros(len(vectors))
            df[list(found)] = list(found.values())
            self.weights = np.log((count + 1) / (df + 1))

    def numbers(self, text: str) -> list[int]:
        index = self.vectors.index
        return [index[word] for word in words_of(text) if word in index]

    def embed(self, texts: Sequence[str]) -> np.ndarray:
        rows = np.zeros((len(texts), self.vectors.matrix.shape[1]))
        for row, text in zip(rows, texts, strict=True):
            numbers = self.numbers(text)
            if numbers:
                row[:] = self.weights[numbers] @ self.vectors.matrix[numbers]
        return unit(rows).astype(np.float32)


class SentenceModel:
    """Granite Embedding 97M Multilingual, a transformer whose positions look both ways, run by ONNX Runtime. The vector of a
    text is the one of its first token, which is there to collect the meaning of the whole."""

    MOST_TOKENS = (
        512  # the statements of the collection are shorter; the model takes more
    )

    def __init__(self, model: Path, tokens: Path, threads: int = 4) -> None:
        import onnxruntime

        options = onnxruntime.SessionOptions()
        options.intra_op_num_threads = threads
        options.log_severity_level = 3
        self.session = onnxruntime.InferenceSession(
            str(model), options, providers=["CPUExecutionProvider"]
        )
        self.tokens = Subwords.read(tokens)
        self.begin = self.tokens.special["<|startoftext|>"]
        self.end = self.tokens.special["<|return|>"]
        self.filler = self.tokens.special["<|endoftext|>"]
        self.name = "sentence model"

    def ids(self, text: str) -> list[int]:
        return [self.begin, *self.tokens.encode(text)[: self.MOST_TOKENS - 2], self.end]

    def embed(
        self, texts: Sequence[str], batch: int = 32, report=lambda done: None
    ) -> np.ndarray:
        """The texts go in batches of similar lengths, because the short ones of a batch are filled up to the longest."""
        rows = [self.ids(text) for text in texts]
        order = sorted(range(len(rows)), key=lambda i: len(rows[i]))
        found: list[np.ndarray | None] = [None] * len(rows)
        for start in range(0, len(order), batch):
            some = order[start : start + batch]
            ids = np.array(padded([rows[i] for i in some], self.filler), dtype=np.int64)
            lengths = np.array([[len(rows[i])] for i in some])
            mask = (np.arange(ids.shape[1]) < lengths).astype(np.int64)
            states = self.session.run(None, {"input_ids": ids, "attention_mask": mask})
            for i, vector in zip(some, unit(states[0][:, 0]), strict=True):
                found[i] = vector
            report(start + len(some))
        return np.stack(found).astype(np.float32)


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    """By the definition, with loops: the reference of the tests."""
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    lengths = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / lengths if lengths else 0.0
