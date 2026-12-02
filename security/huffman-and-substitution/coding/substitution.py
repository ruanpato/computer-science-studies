"""The monoalphabetic substitution cipher: every letter is always replaced by the same other letter.

The key is the alphabet in another order: the letter at position i of the key replaces the letter at position
i of the alphabet. Capitals follow their lower-case letters, so the case of the text is kept.
"""

import random
import secrets
import string
import unicodedata
from dataclasses import dataclass, field

LATIN = string.ascii_lowercase
PORTUGUESE = LATIN + "àáâãçéêíóôõú"
ALPHABETS = {"latin": LATIN, "portuguese": PORTUGUESE}


class InvalidKey(ValueError):
    """The key is not a permutation of the alphabet."""


class OutsideAlphabet(ValueError):
    """The text has a character that the cipher does not replace, and the caller asked to refuse it."""


def check_alphabet(alphabet: str) -> None:
    if len(alphabet) < 2 or len(set(alphabet)) != len(alphabet):
        raise ValueError("an alphabet needs at least two letters, each of them once")
    for letter in alphabet:
        if len(letter.upper()) != 1 or letter.upper().lower() != letter:
            raise ValueError(
                f"{letter!r} cannot be in an alphabet: write lower-case letters with one capital each"
            )


def strip_accents(text: str) -> str:
    """The text without accents and cedillas: 'Não há pão' -> 'Nao ha pao'."""
    decomposed = unicodedata.normalize("NFD", text)
    kept = "".join(c for c in decomposed if unicodedata.category(c) != "Mn")
    return unicodedata.normalize("NFC", kept)


@dataclass(frozen=True, slots=True)
class Key:
    """A key of the cipher, checked when it is made."""

    letters: str
    alphabet: str = LATIN
    _encrypt: dict[int, str] = field(init=False, repr=False, compare=False)
    _decrypt: dict[int, str] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        check_alphabet(self.alphabet)
        letters = self.letters.lower()
        missing = [c for c in self.alphabet if c not in letters]
        repeated = sorted({c for c in letters if letters.count(c) > 1})
        strange = sorted(set(letters) - set(self.alphabet))
        problems = [
            f"{verb} {' '.join(chars)}"
            for verb, chars in (
                ("lacks", missing),
                ("repeats", repeated),
                ("has, from outside the alphabet,", strange),
            )
            if chars
        ]
        if problems:
            raise InvalidKey(
                f"the key must have each of the {len(self.alphabet)} letters of the alphabet once; "
                f"this one {' and '.join(problems)}"
            )
        object.__setattr__(self, "letters", letters)
        object.__setattr__(self, "_encrypt", _table(self.alphabet, letters))
        object.__setattr__(self, "_decrypt", _table(letters, self.alphabet))

    @classmethod
    def generate(cls, seed: int | None = None, alphabet: str = LATIN) -> "Key":
        """A key drawn at random among all the permutations of the alphabet.

        Without a seed the order comes from the random source of the operating system; a seed always gives
        the same key, for examples and tests.
        """
        source = secrets.SystemRandom() if seed is None else random.Random(seed)
        letters = list(alphabet)
        source.shuffle(letters)
        return cls("".join(letters), alphabet)

    @classmethod
    def from_keyword(cls, keyword: str, alphabet: str = LATIN) -> "Key":
        """The letters of the keyword, each of them once, and then the rest of the alphabet in order."""
        folded = "".join(
            c if c in alphabet else strip_accents(c) for c in keyword.lower()
        )
        chosen = [c for c in dict.fromkeys(folded) if c in alphabet]
        if not chosen:
            raise ValueError("the keyword has no letter of the alphabet")
        rest = [c for c in alphabet if c not in chosen]
        return cls("".join(chosen + rest), alphabet)

    def encrypt(self, text: str) -> str:
        """Replace every letter of the alphabet; any other character stays as it is."""
        return text.translate(self._encrypt)

    def decrypt(self, text: str) -> str:
        return text.translate(self._decrypt)

    def inverse(self) -> "Key":
        """The key that encrypts what this one decrypts."""
        return Key(self.decrypt(self.alphabet), self.alphabet)


def _table(source: str, target: str) -> dict[int, str]:
    return {
        ord(case(a)): case(b)
        for a, b in zip(source, target, strict=True)
        for case in (str.lower, str.upper)
    }


def both_cases(alphabet: str) -> frozenset[str]:
    return frozenset(alphabet + alphabet.upper())


def outside(text: str, alphabet: str = LATIN) -> list[str]:
    """The characters of the text that the cipher leaves as they are, each once, in order of appearance."""
    letters = both_cases(alphabet)
    return [c for c in dict.fromkeys(text) if c not in letters]


def prepare(
    text: str, alphabet: str = LATIN, *, accents: str = "keep", others: str = "keep"
) -> str:
    """What is done to a text before it is encrypted.

    accents="strip" takes the accents away; others="drop" deletes what is outside the alphabet, and
    others="reject" refuses the text because of it (OutsideAlphabet).
    """
    if accents == "strip":
        text = strip_accents(text)
    strange = outside(text, alphabet)
    if others == "reject" and strange:
        shown = " ".join(repr(c) for c in strange[:8])
        more = f" and {len(strange) - 8} more" if len(strange) > 8 else ""
        raise OutsideAlphabet(f"outside the alphabet: {shown}{more}")
    if others == "drop":
        letters = both_cases(alphabet)
        text = "".join(c for c in text if c in letters)
    return text


def in_groups(text: str, size: int = 5, per_line: int = 10) -> str:
    """Capitals in groups of the same size, as telegrams had them: the word lengths disappear."""
    groups = [text[i : i + size].upper() for i in range(0, len(text), size)]
    return "\n".join(
        " ".join(groups[i : i + per_line]) for i in range(0, len(groups), per_line)
    )
