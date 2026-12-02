"""The comparison with the library tokenizers, whose results reference/run_tokenizers.py saved once.

The library trains on the pieces of this work, so that both see the same text. It numbers the 256 bytes in an order
of its own, which decides its ties; `train` takes that order in `byte_order`. The merges of the sample text are
saved one by one. Those of the treebank, of its test sentences and of the random pieces are saved as SHA-256.
"""

import hashlib
import json
import random
from collections.abc import Iterable, Iterator, Mapping, Sequence
from typing import NamedTuple

from bpe.corpus import WORK, Parts, available, load_sample, load_treebank
from bpe.pieces import count_pieces
from bpe.storage import escape
from bpe.tokenizer import Tokenizer
from bpe.train import train

SAVED = WORK / "reference" / "tokenizers.json"
TREEBANK_MERGES = 8192 - 257
SAMPLE_MERGES = 10_000  # more than the sample text has
RANDOM_CORPORA = 500


class Row(NamedTuple):
    text: str
    merges: int
    same_order: bool  # with the byte order of the library, are the merges and the test tokens all equal?
    shared: int  # merges in common when each one decides the ties in its own order
    library_tokens: int  # of the test texts
    own_tokens: int


def load_reference() -> dict:
    return json.loads(SAVED.read_text(encoding="utf-8"))


def digest(lines: Iterable[str]) -> str:
    return hashlib.sha256("".join(f"{line}\n" for line in lines).encode()).hexdigest()


def merge_lines(tokenizer: Tokenizer) -> list[str]:
    return [
        f"{escape(tokenizer.tokens[left])} {escape(tokenizer.tokens[right])}"
        for left, right in tokenizer.merges
    ]


def token_lines(tokenizer: Tokenizer, texts: Iterable[str]) -> list[str]:
    """Each text as its tokens, separated by spaces."""
    return [
        " ".join(escape(tokenizer.tokens[i]) for i in tokenizer.encode(text))
        for text in texts
    ]


def random_corpora(count: int = RANDOM_CORPORA) -> Iterator[dict[bytes, int]]:
    """Small corpora of one to four letters, one of them of two bytes, full of ties and of runs of a letter."""
    generator = random.Random(119)
    for _ in range(count):
        letters = "abcé"[: generator.randint(1, 4)]
        corpus = {}
        for _ in range(generator.randint(1, 8)):
            piece = "".join(generator.choices(letters, k=generator.randint(1, 14)))
            corpus[piece.encode()] = generator.randint(1, 5)
        yield corpus


def random_lines(byte_order: Sequence[int]) -> list[str]:
    """The merges of every random corpus, until no pair is left."""
    return [
        " | ".join(
            merge_lines(Tokenizer(train(corpus, 1000, 1, byte_order=byte_order), ()))
        )
        for corpus in random_corpora()
    ]


def compare(
    parts: Parts, merges: int, saved: Mapping, byte_order: Sequence[int]
) -> Row:
    pieces = count_pieces(parts.train)
    own = Tokenizer(train(pieces, merges))
    same = Tokenizer(train(pieces, merges, byte_order=byte_order))
    lines = merge_lines(same)
    tokens = token_lines(same, parts.test)
    return Row(
        parts.name,
        len(own.merges),
        digest(lines) == saved["merges_sha256"]
        and digest(tokens) == saved["test_sha256"],
        len(set(merge_lines(own)) & set(lines)),
        saved["test_tokens"],
        sum(len(own.encode(text)) for text in parts.test),
    )


def compare_all() -> list[Row]:
    """The sample text, and the treebank when it has been fetched."""
    saved = load_reference()
    order = saved["byte_order"]
    rows = [compare(load_sample(), SAMPLE_MERGES, saved["sample"], order)]
    if available():
        rows.append(compare(load_treebank(), TREEBANK_MERGES, saved["treebank"], order))
    return rows
