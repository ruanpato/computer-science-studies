"""The subword tokens of a published model, read from its tokenizer.json.

The idea is the one of the tokenizer of this area, bytes merged pair by pair, with the differences of these two models: the
text is cut by the regular expression that the file brings, and the token of a merge is the one whose bytes are the two parts
together. The tokens were numbered in the order in which they were learned, so the first merge to apply is the one that gives
the lowest number.
"""

import json
import unicodedata
from collections.abc import Iterable, Mapping, Sequence
from itertools import pairwise
from pathlib import Path

import regex

CACHE_SIZE = 100_000


def byte_characters() -> dict[str, int]:
    """The character that the file writes for each byte: itself when it is printable, or one from U+0100 on."""
    printable = [*range(0x21, 0x7F), *range(0xA1, 0xAD), *range(0xAE, 0x100)]
    others = [value for value in range(256) if value not in printable]
    return {chr(value): value for value in printable} | {
        chr(256 + i): value for i, value in enumerate(others)
    }


class Subwords:
    def __init__(
        self,
        tokens: Mapping[bytes, int],
        pattern: str,
        special: Mapping[str, int],
        composed: bool = False,
    ) -> None:
        self.ids = dict(tokens)
        self.special = dict(special)
        self.composed = (
            composed  # whether an accent is joined to its letter first (Unicode NFC)
        )
        self.pattern = regex.compile(pattern)
        self.bytes_of = {number: token for token, number in self.ids.items()}
        self.bytes_of |= {n: name.encode() for name, n in self.special.items()}
        self._cache: dict[str, list[int]] = {}

    @classmethod
    def read(cls, path: Path) -> "Subwords":
        with open(path, encoding="utf-8") as file:
            saved = json.load(file)
        of = byte_characters()
        split = saved["pre_tokenizer"]["pretokenizers"][0]
        normalizer = saved["normalizer"]
        return cls(
            {
                bytes(of[character] for character in text): number
                for text, number in saved["model"]["vocab"].items()
            },
            split["pattern"]["Regex"],
            {added["content"]: added["id"] for added in saved["added_tokens"]},
            composed=normalizer is not None and normalizer["type"] == "NFC",
        )

    def encode_piece(self, piece: bytes) -> list[int]:
        """Join the pair that makes the token with the lowest number, as long as some pair makes one. A byte that the
        vocabulary does not have, which is a control character or part of a rare one, gives no token."""
        if piece in self.ids:
            return [self.ids[piece]]
        parts = [bytes([value]) for value in piece]
        while True:
            joined = [self.ids.get(a + b, -1) for a, b in pairwise(parts)]
            known = [number for number in joined if number >= 0]
            if not known:
                return [self.ids[part] for part in parts if part in self.ids]
            at = joined.index(min(known))
            parts[at : at + 2] = [parts[at] + parts[at + 1]]

    def encode(self, text: str) -> list[int]:
        """The ids of a text. The name of a special token written in it is text like any other, so that a passage cannot end
        its own quotation."""
        if self.composed:
            text = unicodedata.normalize("NFC", text)
        ids: list[int] = []
        for piece in self.pattern.findall(text):
            found = self._cache.get(piece)
            if found is None:
                found = self.encode_piece(piece.encode("utf-8"))
                if len(self._cache) >= CACHE_SIZE:
                    self._cache.clear()
                self._cache[piece] = found
            ids += found
        return ids

    def decode(self, ids: Iterable[int]) -> str:
        return b"".join(self.bytes_of[i] for i in ids).decode("utf-8", "replace")


def padded(rows: Sequence[Sequence[int]], filler: int) -> list[list[int]]:
    """The rows with the same length: the short ones end with the filler."""
    width = max(len(row) for row in rows)
    return [[*row, *[filler] * (width - len(row))] for row in rows]
