r"""The text format of a tokenizer: version, special tokens and merges, one per line.

    bpe 1
    special <|endoftext|>
    merges 3
    p a
    \s pa
    \spa t

The file is UTF-8 with LF at the end of every line. The first line is the name and the version of the format.
Each `special` line, if any, is a special token. `merges` gives the number of lines that follow, so that a
file cut short is noticed. Each of them is a merge: its left and its right token, separated by one space, in
the order they were learned. A token is written as its text, with these escapes:

    \s  a space        \n  a line feed        \\  a backslash
    \xNN  a byte that is not part of a printable character, as two hexadecimal digits

The bytes are enough to name a token because the training never makes the same string twice.
"""

from pathlib import Path

from bpe.tokenizer import Tokenizer

HEADER = "bpe 1"
NAMED = {" ": r"\s", "\n": r"\n", "\\": r"\\"}
FROM_NAME = {"s": b" ", "n": b"\n", "\\": b"\\"}


class FormatError(ValueError):
    pass


def escape(token: bytes) -> str:
    """b' p\\xc3\\xa3' -> '\\spã', and b'\\xc3' alone -> '\\xc3'."""
    written = []
    for character in token.decode("utf-8", "surrogateescape"):
        if character in NAMED:
            written.append(NAMED[character])
        elif character.isprintable():
            written.append(character)
        else:
            raw = character.encode("utf-8", "surrogateescape")
            written.append("".join(f"\\x{value:02x}" for value in raw))
    return "".join(written)


def unescape(written: str) -> bytes:
    token = bytearray()
    i = 0
    while i < len(written):
        if written[i] != "\\":
            token += written[i].encode("utf-8")
            i += 1
            continue
        name = written[i + 1 : i + 2]
        if name in FROM_NAME:
            token += FROM_NAME[name]
            i += 2
            continue
        digits = written[i + 2 : i + 4]
        if (
            name != "x"
            or len(digits) != 2
            or not set(digits) <= set("0123456789abcdef")
        ):
            raise FormatError(f"unknown escape in {written!r}")
        token.append(int(digits, 16))
        i += 4
    return bytes(token)


def dumps(tokenizer: Tokenizer) -> str:
    lines = [HEADER]
    lines += [f"special {escape(name.encode('utf-8'))}" for name in tokenizer.special]
    lines.append(f"merges {len(tokenizer.merges)}")
    lines += [
        f"{escape(tokenizer.tokens[left])} {escape(tokenizer.tokens[right])}"
        for left, right in tokenizer.merges
    ]
    return "\n".join(lines) + "\n"


def loads(text: str) -> Tokenizer:
    lines = text.split("\n")
    if lines[0] != HEADER:
        raise FormatError(f"the first line must be '{HEADER}'")
    if lines.pop() != "":
        raise FormatError("the last line does not end: the file was cut short")
    at = 1
    special = []
    while at < len(lines) and lines[at].startswith("special "):
        name = unescape(lines[at].removeprefix("special "))
        try:
            special.append(name.decode("utf-8"))
        except UnicodeDecodeError as error:
            raise FormatError(f"line {at + 1}: the name is not UTF-8") from error
        at += 1
    name, _, number = lines[at].partition(" ") if at < len(lines) else ("", "", "")
    if name != "merges" or not (number.isascii() and number.isdigit()):
        raise FormatError(f"line {at + 1} must be 'merges' and their number")
    rows = lines[at + 1 :]
    if len(rows) != int(number):
        raise FormatError(f"there are {len(rows)} merges, not the {number} announced")
    ids = {bytes([value]): value for value in range(256)}
    merges = []
    for line, row in enumerate(rows, at + 2):
        sides = row.split(" ")
        if len(sides) != 2:
            raise FormatError(f"line {line} must have two tokens and one space")
        left, right = (unescape(side) for side in sides)
        for side in (left, right):
            if side not in ids:
                raise FormatError(f"line {line}: {escape(side)!r} is not a token yet")
        if left + right in ids:
            raise FormatError(f"line {line} makes a token that already exists")
        merges.append((ids[left], ids[right]))
        ids[left + right] = 255 + len(merges)
    return Tokenizer(merges, special)


def save(tokenizer: Tokenizer, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dumps(tokenizer), encoding="utf-8", newline="\n")


def load(path: Path) -> Tokenizer:
    try:
        return loads(Path(path).read_bytes().decode("utf-8"))
    except UnicodeDecodeError as error:
        raise FormatError("the file is not UTF-8") from error
