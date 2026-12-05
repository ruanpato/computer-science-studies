"""The models and the vectors that the commands share. The vectors of a collection are computed once and kept in build/ with a
digest of the texts they came from, so that vectors of other texts are never used."""

import hashlib
import os
import time
from collections.abc import Callable
from pathlib import Path

import numpy as np
from ptindex.paths import Dataset, DatasetMissing, checked
from wordvec import runs
from wordvec.vectors import Vectors

from dense.experiment import Engine
from dense.passages import COLLECTIONS, Collection
from dense.paths import BUILD, SENTENCE, SENTENCE_MODEL, SENTENCE_TOKENS, WORD_VECTORS
from dense.vectors import SentenceModel, WordMean

Say = Callable[[str], None]


class VectorsMissing(Exception):
    pass


def digest(texts: list[str]) -> str:
    return hashlib.sha256("\0".join(texts).encode("utf-8")).hexdigest()


def replaced(path: Path, write: Callable[[Path], object]) -> None:
    """Writes a file under another name until it is complete."""
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(f".{path.stem}-{os.getpid()}{path.suffix}")
    try:
        write(partial)
        partial.replace(path)
    finally:
        partial.unlink(missing_ok=True)


def village_vectors(say: Say) -> Vectors:
    """The word vectors of Vila Marreca, learned in seconds and kept."""
    path = BUILD / "village-words.txt"
    if not path.is_file():
        say("Learning the word vectors of Vila Marreca; this happens once.")
        vectors, _ = runs.learn(runs.PLANS["village"], checkpoints=0)
        replaced(path, vectors.save)
    return Vectors.load(path)


def word_vectors(collection: str, say: Say) -> Vectors:
    if collection == "village":
        return village_vectors(say)
    if not WORD_VECTORS.is_file():
        raise VectorsMissing(
            "There are no word vectors of Wikipedia."
            "\n  Learn them with: ./run self-study/nlp/word-embeddings run train"
        )
    return Vectors.load(WORD_VECTORS)


def missing(datasets: tuple[Dataset, ...]) -> Dataset | None:
    return next((d for d in datasets if not d.path.is_file()), None)


def sentence_model(threads: int) -> SentenceModel:
    if gone := missing(SENTENCE):
        raise DatasetMissing(gone, gone.path)
    return SentenceModel(checked(SENTENCE_MODEL), checked(SENTENCE_TOKENS), threads)


def sentence_rows(collection: Collection, model: SentenceModel, say: Say) -> np.ndarray:
    """The vectors of the passages, from build/ when they are there."""
    path = BUILD / f"{collection.name}-sentences.npz"
    texts = [passage.text for passage in collection.passages]
    mark = digest([SENTENCE_MODEL.sha256, *texts])
    if path.is_file():
        with np.load(path) as saved:
            if str(saved["digest"]) == mark:
                return saved["rows"]
    if len(texts) > 100:
        say(f"Turning {len(texts):,} passages into vectors; this happens once and takes minutes.")  # fmt: skip
    started, told = time.perf_counter(), 0

    def report(done: int) -> None:
        nonlocal told
        if len(texts) > 100 and done * 10 // len(texts) > told:
            told = done * 10 // len(texts)
            say(f"  {done / len(texts):4.0%}  {time.perf_counter() - started:.0f} s")

    rows = model.embed(texts, report=report)
    replaced(path, lambda to: np.savez(to, rows=rows, digest=mark))
    return rows


WORDS = ("words", "idf")


def open_engine(name: str, ways: tuple[str, ...], threads: int, say: Say) -> Engine:
    """The searches over a collection, with the kinds of vectors asked for: words, idf, sentences."""
    collection = COLLECTIONS[name]()
    engine = Engine.of(collection)
    if any(way in WORDS for way in ways):
        vectors = word_vectors(name, say)
        texts = [passage.text for passage in collection.passages]
        for way in ways:
            if way in WORDS:
                engine.add(way, WordMean(vectors, texts if way == "idf" else None))
    if "sentences" in ways:
        model = sentence_model(threads)
        engine.add("sentences", model, sentence_rows(collection, model, say))
    return engine
