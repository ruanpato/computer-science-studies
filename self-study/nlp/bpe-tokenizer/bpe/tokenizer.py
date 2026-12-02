"""From text to token ids and back, with the merges that the training learned.

The ids of a tokenizer with m merges and s special tokens, `size` = 256 + m + s in all:

    0 to 255                the bytes
    256 to 255 + m          the token of each merge, in the order they were learned
    256 + m onwards         the special tokens, in the order given
"""

import re
from collections.abc import Iterable, Sequence
from itertools import pairwise

from bpe.pieces import split_pieces
from bpe.train import BYTES, Pair, merge_pair

END_OF_TEXT = "<|endoftext|>"
CACHE_SIZE = 100_000


class Tokenizer:
    def __init__(
        self, merges: Iterable[Sequence[int]], special: Sequence[str] = (END_OF_TEXT,)
    ) -> None:
        self.merges: list[Pair] = [(merge[0], merge[1]) for merge in merges]
        self.special = tuple(special)
        self.tokens = [bytes([value]) for value in range(BYTES)]  # the bytes of each id
        for left, right in self.merges:
            if not (0 <= left < len(self.tokens) and 0 <= right < len(self.tokens)):
                raise ValueError(
                    f"merge {len(self.tokens) - BYTES + 1} uses a token that does not exist yet"
                )
            self.tokens.append(self.tokens[left] + self.tokens[right])
        self.rank = {pair: BYTES + i for i, pair in enumerate(self.merges)}
        if len(set(self.tokens)) != len(self.tokens):
            raise ValueError("two merges make the same token")
        if "" in self.special or len(set(self.special)) != len(self.special):
            raise ValueError("the special tokens must be different and not empty")
        self.special_ids = {
            name: len(self.tokens) + i for i, name in enumerate(self.special)
        }
        self.tokens += [name.encode("utf-8") for name in self.special]
        longest_first = sorted(self.special, key=len, reverse=True)
        self._special_pattern = re.compile(
            f"({'|'.join(re.escape(name) for name in longest_first)})"
        )
        self._cache: dict[str, list[int]] = {}

    @property
    def size(self) -> int:
        """How many ids there are: the size of the embedding table of a model that uses them."""
        return len(self.tokens)

    @property
    def end_of_text(self) -> int:
        return self.special_ids[END_OF_TEXT]

    def first(self, merges: int) -> "Tokenizer":
        """The tokenizer of a smaller vocabulary: the first merges are the same whatever the number asked."""
        if not 0 <= merges <= len(self.merges):
            raise ValueError(f"there are {len(self.merges)} merges, not {merges}")
        return Tokenizer(self.merges[:merges], self.special)

    def encode_piece(self, piece: bytes) -> list[int]:
        """Merge the pair that was learned first, as long as some adjacent pair was learned."""
        ids = list(piece)
        while len(ids) > 1:
            pair = min(
                pairwise(ids),
                key=lambda p: self.rank.get(p, self.size),
            )
            if pair not in self.rank:
                break
            ids = merge_pair(ids, pair, self.rank[pair])
        return ids

    def encode(self, text: str, special: bool = False) -> list[int]:
        """The ids of the text. With `special`, the names of special tokens in it become their single ids.

        By default a special token written in a text is text like any other, so that a document cannot end
        another one by naming the token.
        """
        if not special or not self.special:
            return self._encode_text(text)
        ids: list[int] = []
        for part in self._special_pattern.split(text):
            if part in self.special_ids:
                ids.append(self.special_ids[part])
            else:
                ids += self._encode_text(part)
        return ids

    def _encode_text(self, text: str) -> list[int]:
        ids: list[int] = []
        for piece in split_pieces(text):
            found = self._cache.get(piece)
            if found is None:
                found = self.encode_piece(piece.encode("utf-8"))
                if len(self._cache) >= CACHE_SIZE:
                    self._cache.clear()
                self._cache[piece] = found
            ids += found
        return ids

    def decode_bytes(self, ids: Iterable[int]) -> bytes:
        parts = []
        for token in ids:
            if not 0 <= token < self.size:
                raise ValueError(f"id {token} is not between 0 and {self.size - 1}")
            parts.append(self.tokens[token])
        return b"".join(parts)

    def decode(self, ids: Iterable[int], errors: str = "replace") -> str:
        """The text of the ids. Ids cut in the middle of a character give U+FFFD, or an error with 'strict'."""
        return self.decode_bytes(ids).decode("utf-8", errors)
