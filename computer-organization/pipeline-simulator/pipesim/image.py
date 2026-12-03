"""Program images: the machine code and the data of a program, as text.

An image has one line per run of up to eight words. `T` starts a line of instructions and `D` a line
of data; then come the address of the first word and the words, in hexadecimal. What follows `#` is a
comment, and data that no line gives is zero.

    T 0x00400000 00a00893 00500293
    D 0x10010000 0000002a
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

TEXT_START = 0x00400000
WORDS_PER_LINE = 8


class ImageError(ValueError):
    """An image that cannot be read."""


@dataclass
class Image:
    """A program in memory: its instructions from TEXT_START on, and the words of data by address."""

    name: str
    text: list[int]
    data: dict[int, int] = field(default_factory=dict)

    @property
    def text_end(self) -> int:
        return TEXT_START + 4 * len(self.text)

    def segments(self) -> list[tuple[int, int]]:
        """Every word of the program with its address, first the instructions and then the data."""
        code = [(TEXT_START + 4 * i, word) for i, word in enumerate(self.text)]
        return code + sorted(self.data.items())


def format_image(image: Image, comments: list[str] | None = None) -> str:
    """The text of an image; a group of eight words of data that are all zero gets no line."""
    lines = [f"# {comment}" for comment in comments or []]
    for start in range(0, len(image.text), WORDS_PER_LINE):
        words = image.text[start : start + WORDS_PER_LINE]
        lines.append(_line("T", TEXT_START + 4 * start, words))
    size = 4 * WORDS_PER_LINE
    for group in sorted({address // size for address, word in image.data.items() if word}):
        words = [image.data.get(group * size + 4 * i, 0) for i in range(WORDS_PER_LINE)]
        lines.append(_line("D", group * size, words))
    return "".join(f"{line}\n" for line in lines)


def _line(kind: str, address: int, words: list[int]) -> str:
    return f"{kind} 0x{address:08x} " + " ".join(f"{word:08x}" for word in words)


def parse_image(text: str, name: str) -> Image:
    words: dict[int, int] = {}
    data: dict[int, int] = {}
    for number, line in enumerate(text.splitlines(), 1):
        fields = line.split("#")[0].split()
        if not fields:
            continue
        kind, *rest = fields
        if kind not in ("T", "D") or len(rest) < 2:
            raise ImageError(
                f"{name}, line {number}: expected T or D, an address and words, not {line.strip()!r}"
            )
        try:
            address, *values = (int(value, 16) for value in rest)
        except ValueError:
            raise ImageError(
                f"{name}, line {number}: an address or a word is not hexadecimal"
            ) from None
        if address % 4 or any(not 0 <= value < 1 << 32 for value in values):
            raise ImageError(
                f"{name}, line {number}: addresses are multiples of 4 and words have 32 bits"
            )
        target = words if kind == "T" else data
        target.update((address + 4 * i, value) for i, value in enumerate(values))
    addresses = sorted(words)
    if not addresses:
        raise ImageError(f"{name}: no line T, so the program has no instructions")
    if addresses != [TEXT_START + 4 * i for i in range(len(addresses))]:
        raise ImageError(
            f"{name}: the instructions must fill the memory from 0x{TEXT_START:08x} on, with no gap"
        )
    return Image(name, [words[address] for address in addresses], data)


def read_image(path: str | Path) -> Image:
    path = Path(path)
    return parse_image(path.read_text(encoding="utf-8"), path.stem)
