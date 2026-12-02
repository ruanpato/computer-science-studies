"""The .huf file: a header with the canonical code, and the bits of the text.

    magic      4 bytes   HUF1
    size       varint    bytes of the original
    checksum   4 bytes   CRC-32 of the original, the highest byte first
    longest    varint    L, the length of the longest code
    per length L varints how many codes have 1, 2, ..., L bits
    symbols    n bytes   the symbols, by code length and then by value
    payload              the codes, one after the other, from the highest bit; zeros fill the last byte

An empty file ends after the checksum.

A varint holds an integer in groups of 7 bits, the lowest group first; the top bit of a byte says that another
one follows. The codes themselves are not stored: a canonical code is known from its lengths.
"""

import zlib
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from coding.huffman import (
    build_tree,
    canonical_codes,
    code_lengths,
    count_symbols,
    tree_codes,
)

MAGIC = b"HUF1"
CHUNK = 1 << 16


class FormatError(ValueError):
    """The bytes are not a complete, undamaged .huf file."""


def varint(value: int) -> bytes:
    groups = bytearray()
    while value >= 0x80:
        groups.append(value & 0x7F | 0x80)
        value >>= 7
    groups.append(value)
    return bytes(groups)


class Reader:
    """Takes the fields of the header from the front of the file."""

    def __init__(self, data: bytes) -> None:
        self.data = data
        self.position = 0

    def take(self, count: int) -> bytes:
        field = self.data[self.position : self.position + count]
        if len(field) < count:
            raise FormatError("the file ends in the middle of the header")
        self.position += count
        return field

    def varint(self) -> int:
        value = 0
        for shift in range(0, 64, 7):
            byte = self.take(1)[0]
            value |= (byte & 0x7F) << shift
            if byte < 0x80:
                return value
        raise FormatError("a number of the header is too long")


@dataclass(frozen=True, slots=True)
class Header:
    size: int
    checksum: int
    per_length: tuple[int, ...]  # per_length[i] codes have i + 1 bits
    symbols: bytes
    length: int  # bytes of the header itself


def pack_bits(data: bytes, codes: dict[int, str]) -> bytes:
    """The codes of the bytes of data, one after the other, filled with zeros up to a whole byte."""
    packed = bytearray()
    rest = ""
    for start in range(0, len(data), CHUNK):
        bits = rest + "".join(map(codes.__getitem__, data[start : start + CHUNK]))
        whole = len(bits) - len(bits) % 8
        rest = bits[whole:]
        if whole:
            packed += int(bits[:whole], 2).to_bytes(whole // 8)
    if rest:
        packed.append(int(rest.ljust(8, "0"), 2))
    return bytes(packed)


def compress(data: bytes) -> bytes:
    """The .huf file of data."""
    head = MAGIC + varint(len(data)) + zlib.crc32(data).to_bytes(4)
    if not data:
        return head
    codes = canonical_codes(code_lengths(tree_codes(build_tree(count_symbols(data)))))
    ordered = sorted(codes, key=lambda symbol: (len(codes[symbol]), symbol))
    longest = len(codes[ordered[-1]])
    per_length = [0] * longest
    for code in codes.values():
        per_length[len(code) - 1] += 1
    table = varint(longest) + b"".join(map(varint, per_length)) + bytes(ordered)
    return head + table + pack_bits(data, codes)


def read_header(blob: bytes) -> Header:
    """The header of a .huf file, with the checks that need no payload."""
    reader = Reader(blob)
    if blob[: len(MAGIC)] != MAGIC:
        raise FormatError("not a .huf file: it does not start with HUF1")
    reader.take(len(MAGIC))
    size = reader.varint()
    checksum = int.from_bytes(reader.take(4))
    if size == 0:
        return Header(0, checksum, (), b"", reader.position)
    longest = reader.varint()
    if not 1 <= longest <= 255:
        raise FormatError(f"the longest code cannot have {longest} bits")
    per_length = tuple(reader.varint() for _ in range(longest))
    if not 1 <= sum(per_length) <= 256:
        raise FormatError(f"the table cannot have {sum(per_length)} symbols")
    symbols = reader.take(sum(per_length))
    if len(set(symbols)) != len(symbols):
        raise FormatError("the table has the same symbol twice")
    used = sum(count << (longest - i) for i, count in enumerate(per_length, 1))
    if used != 1 << longest and per_length != (1,):
        raise FormatError("the code lengths do not form a complete prefix code")
    return Header(size, checksum, per_length, symbols, reader.position)


def bits_of(payload: bytes) -> Iterator[int]:
    for byte in payload:
        for shift in range(7, -1, -1):
            yield byte >> shift & 1


def unpack_bits(
    payload: bytes, size: int, per_length: Sequence[int], symbols: bytes
) -> bytes:
    """The first size symbols of the payload.

    In a canonical code the codes of one length are consecutive numbers. So the decoder keeps, for the length
    read so far, the number of the first code (first) and the position of its symbol in the table (index): a
    number below first + count is a whole code, and any other is the beginning of a longer one.
    """
    if size > 8 * len(payload):
        raise FormatError("the file ends before the text does")
    text = bytearray()
    bits = bits_of(payload)
    for _ in range(size):
        value = first = index = 0
        for count in per_length:
            bit = next(bits, None)
            if bit is None:
                raise FormatError("the file ends before the text does")
            value = value << 1 | bit
            if value < first + count:
                text.append(symbols[index + value - first])
                break
            index += count
            first = (first + count) << 1
        else:
            raise FormatError("the payload has a code that is not in the table")
    rest = list(bits)
    if len(rest) >= 8 or any(rest):
        raise FormatError("there is something after the end of the text")
    return bytes(text)


def decompress(blob: bytes) -> bytes:
    """The bytes that compress() received. A damaged file raises FormatError."""
    header = read_header(blob)
    data = unpack_bits(
        blob[header.length :], header.size, header.per_length, header.symbols
    )
    if zlib.crc32(data) != header.checksum:
        raise FormatError(
            "the checksum of the text does not match: the file is damaged"
        )
    return data
