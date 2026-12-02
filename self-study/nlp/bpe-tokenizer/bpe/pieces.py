"""The text cut into pieces before any pair is counted: no token crosses the border of two pieces.

A piece is a word, a number or a run of punctuation, with the one space before it, or a run of blanks. The
pieces put side by side are the text again, character by character.
"""

import re
from collections import Counter
from collections.abc import Iterable

# A letter may carry combining marks, so that "a" + U+0303 stays in its word just as the single "ã" does.
PIECE = re.compile(
    r" ?(?:[^\W\d_][̀-ͯ]*)+"  # a word
    r"| ?\d+"  # a number
    r"| ?(?:[^\w\s]|_)+"  # punctuation, symbols, emoji
    r"|\s+(?!\S)"  # blanks, but the last one before a word, which belongs to the word when it is a space
    r"|\s+"
)


def split_pieces(text: str) -> list[str]:
    """'O pato, 3 pães.' -> ['O', ' pato', ',', ' 3', ' pães', '.']"""
    return PIECE.findall(text)


def count_pieces(texts: Iterable[str]) -> Counter[bytes]:
    """How many times each piece occurs in the texts, as UTF-8 bytes: all that the training looks at."""
    counts: Counter[str] = Counter()
    for text in texts:
        counts.update(split_pieces(text))
    return Counter({piece.encode("utf-8"): n for piece, n in counts.items()})
