"""Measures on held-out text: tokens per word for each vocabulary size, the baselines and the timings."""

import time
from collections.abc import Callable, Iterable, Sequence
from typing import NamedTuple

from bpe.pieces import count_pieces, split_pieces
from bpe.tokenizer import Tokenizer
from bpe.train import BYTES, train, train_naive


class SizeRow(NamedTuple):
    size: int  # ids of the vocabulary, special tokens included
    tokens: int
    per_word: float  # tokens for each whitespace-separated word
    bytes_per_token: float
    whole_words: float  # share of the words of letters that came out as one token


class UnitRow(NamedTuple):
    unit: str
    vocabulary: int
    tokens: int
    per_word: float
    unseen: (
        float  # share of the tokens of the test texts that are not in the vocabulary
    )


class TimeRow(NamedTuple):
    texts: int
    size: int  # bytes of the texts
    pieces: int  # different pieces
    naive: float  # seconds
    incremental: float
    full: float  # seconds of the incremental training up to the whole vocabulary
    encode: float  # seconds to encode the texts with that vocabulary


def count_words(texts: Iterable[str]) -> int:
    return sum(len(text.split()) for text in texts)


def count_bytes(texts: Iterable[str]) -> int:
    return sum(len(text.encode("utf-8")) for text in texts)


def is_word(piece: str) -> bool:
    return piece.lstrip(" ")[:1].isalpha()


def measure(tokenizer: Tokenizer, texts: Sequence[str]) -> SizeRow:
    tokens = sum(len(tokenizer.encode(text)) for text in texts)
    words = [p for text in texts for p in split_pieces(text) if is_word(p)]
    whole = sum(len(tokenizer.encode(word)) == 1 for word in words)
    return SizeRow(
        tokenizer.size,
        tokens,
        tokens / count_words(texts),
        count_bytes(texts) / tokens,
        whole / len(words),
    )


def by_size(
    tokenizer: Tokenizer, sizes: Iterable[int], texts: Sequence[str]
) -> list[SizeRow]:
    """One row per vocabulary size that the tokenizer reaches, cut from the same list of merges."""
    base = BYTES + len(tokenizer.special)
    return [
        measure(tokenizer.first(size - base), texts)
        for size in sorted(set(sizes))
        if base <= size <= tokenizer.size
    ]


def by_unit(
    tokenizer: Tokenizer, train_texts: Sequence[str], test_texts: Sequence[str]
) -> list[UnitRow]:
    """Bytes, characters and whitespace-separated words beside the tokens of the tokenizer."""
    words = count_words(test_texts)

    def row(unit: str, cut: Callable[[str], Sequence[str]]) -> UnitRow:
        known = {token for text in train_texts for token in cut(text)}
        found = [token for text in test_texts for token in cut(text)]
        unseen = sum(token not in known for token in found)
        return UnitRow(
            unit, len(known), len(found), len(found) / words, unseen / len(found)
        )

    size = count_bytes(test_texts)
    tokens = measure(tokenizer, test_texts)
    return [
        UnitRow("bytes", BYTES, size, size / words, 0.0),
        row("characters", list),
        UnitRow("BPE tokens", tokens.size, tokens.tokens, tokens.per_word, 0.0),
        row("words", str.split),
    ]


def timed[T](work: Callable[..., T], *args: object) -> tuple[float, T]:
    start = time.perf_counter()
    result = work(*args)
    return time.perf_counter() - start, result


def timings(
    texts: Sequence[str], size: int, few: int = 50, parts: int = 4
) -> list[TimeRow]:
    """Training and encoding as the corpus doubles, from 1/2^(parts-1) of the texts to all of them.

    Both trainings learn the `few` first merges; only the incremental one goes on to the whole vocabulary.
    """
    rows = []
    for part in reversed(range(parts)):
        share = texts[: len(texts) >> part]
        pieces = count_pieces(share)
        naive, _ = timed(train_naive, pieces, few)
        incremental, _ = timed(train, pieces, few)
        full, merges = timed(train, pieces, size - BYTES - 1)
        tokenizer = Tokenizer(merges)
        encode, _ = timed(lambda t, s: [t.encode(text) for text in s], tokenizer, share)
        rows.append(
            TimeRow(
                len(share),
                count_bytes(share),
                len(pieces),
                naive,
                incremental,
                full,
                encode,
            )
        )
    return rows
