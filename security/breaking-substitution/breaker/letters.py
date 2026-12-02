"""Texts as sequences of numbers: 0 to 25 for the letters a to z, 26 for what separates words.

With the spaces, every run of characters that are not letters is one separator, and the text has one at each end.
Without them, only the letters are left, as in a telegram in groups of five. An accented letter of a ciphertext
was not replaced by the cipher, so it is neither: it becomes a GAP, and the pairs that touch it are not counted.
"""

import numpy as np

from coding.substitution import LATIN, strip_accents

SEPARATOR = 26
GAP = -1

_NUMBER = {letter: i for i, letter in enumerate(LATIN)}
_NUMBER |= {letter.upper(): i for letter, i in _NUMBER.items()}


def to_numbers(text: str, spaces: bool) -> np.ndarray:
    numbers: list[int] = [SEPARATOR] if spaces else []
    for character in text:
        number = _NUMBER.get(character)
        if number is None:
            if character.isalpha():
                number = GAP
            elif spaces and numbers[-1] != SEPARATOR:
                number = SEPARATOR
            else:
                continue
        numbers.append(number)
    if spaces and numbers[-1] != SEPARATOR:
        numbers.append(SEPARATOR)
    return np.array(numbers, dtype=np.int64)


def plain_numbers(text: str, spaces: bool) -> np.ndarray:
    """The numbers of a text in Portuguese, without its accents, as the model reads it."""
    return to_numbers(strip_accents(text), spaces)


def letter_count(text: str) -> int:
    return sum(character in _NUMBER for character in text)


def count_ngrams(numbers: np.ndarray, order: int, size: int) -> np.ndarray:
    """How many times each n-gram appears, in an array with one axis per position; those with a GAP are skipped."""
    shape = (size,) * order
    if len(numbers) < order:
        return np.zeros(shape, dtype=np.int64)
    windows = np.lib.stride_tricks.sliding_window_view(numbers, order)
    windows = windows[(windows != GAP).all(axis=1)]
    flat = np.ravel_multi_index(tuple(windows.T), shape)
    return np.bincount(flat, minlength=size**order).reshape(shape)


def looks_grouped(text: str) -> bool:
    """Whether the spaces are only those of groups of one size, which say nothing about the words."""
    groups = text.split()
    sizes = {len(group) for group in groups[:-1]}
    return (
        len(groups) >= 4
        and len(sizes) == 1
        and sizes.pop() >= len(groups[-1])
        and all(group.isalpha() for group in groups)
    )
