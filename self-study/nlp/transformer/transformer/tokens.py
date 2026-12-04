"""Text to ids and back: one id per character, or the subword tokens of self-study/nlp/bpe-tokenizer."""

from collections.abc import Iterable, Sequence
from typing import Protocol

from transformer import siblings  # noqa: F401  (puts bpe on the path)

from bpe import storage  # isort: skip
from bpe.pieces import count_pieces  # isort: skip
from bpe.tokenizer import Tokenizer  # isort: skip
from bpe.train import BYTES, train  # isort: skip

KINDS = ("characters", "subwords")


class Tokens(Protocol):
    kind: str

    @property
    def size(self) -> int: ...  # the ids are the numbers below it

    @property
    def end_of_text(self) -> int: ...

    def encode(self, text: str) -> list[int]: ...

    def decode(self, ids: Sequence[int]) -> str: ...

    def dumps(self) -> str: ...


class Characters:
    """The characters of a text, in the order of Unicode, then one id for any other and one for the end of a text."""

    kind = "characters"
    UNKNOWN = "�"

    def __init__(self, characters: Iterable[str]) -> None:
        self.characters = sorted(set(characters) - {self.UNKNOWN})
        self.ids = {character: i for i, character in enumerate(self.characters)}
        self.unknown = len(self.characters)
        self.end_of_text = self.unknown + 1
        self.size = self.unknown + 2

    def encode(self, text: str) -> list[int]:
        return [self.ids.get(character, self.unknown) for character in text]

    def decode(self, ids: Sequence[int]) -> str:
        names = [*self.characters, self.UNKNOWN, ""]
        return "".join(names[i] for i in ids)

    def dumps(self) -> str:
        return "".join(self.characters)


class Subwords:
    """The tokenizer of self-study/nlp/bpe-tokenizer, with an end of text that decodes to nothing."""

    kind = "subwords"

    def __init__(self, tokenizer: Tokenizer) -> None:
        self.tokenizer = tokenizer
        self.size = tokenizer.size
        self.end_of_text = tokenizer.end_of_text

    def encode(self, text: str) -> list[int]:
        return self.tokenizer.encode(text)

    def decode(self, ids: Sequence[int]) -> str:
        return self.tokenizer.decode([i for i in ids if i != self.end_of_text])

    def dumps(self) -> str:
        return storage.dumps(self.tokenizer)


def learn(kind: str, texts: Sequence[str], size: int) -> Tokens:
    """The vocabulary of a text. The size counts for subwords only, and is smaller when no pair is left to join."""
    if kind == "characters":
        return Characters("".join(texts))
    if kind == "subwords":
        if size <= BYTES:
            raise ValueError(f"a vocabulary of subwords has at least {BYTES + 1} ids")
        return Subwords(Tokenizer(train(count_pieces(texts), size - BYTES - 1)))
    raise ValueError(f"the kinds of tokens are {' and '.join(KINDS)}")


def loads(kind: str, written: str) -> Tokens:
    return (
        Characters(written)
        if kind == "characters"
        else Subwords(storage.loads(written))
    )


def visible(tokens: Tokens, token: int) -> str:
    """One token on one line: the space as an open box, and the end of a text as a square."""
    if token == tokens.end_of_text:
        return "■"
    return (
        tokens.decode([token]).replace(" ", "␣").replace("\n", "↵").replace("\r", "↵")
    )
