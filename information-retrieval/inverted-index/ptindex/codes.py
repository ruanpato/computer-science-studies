"""Codes for lists of positive integers: the gaps of the posting lists are small, so they take few bits.

- raw: four bytes each, least significant byte first; the baseline.
- vbyte: variable-byte code, seven bits of the number per byte, most significant first; the high bit marks
  the last byte of a number. 1 to 127 take one byte, up to 16,383 two.
- gamma: Elias gamma code, the length of the binary form in unary and then its bits without the leading one:
  1 -> 1, 2 -> 010, 5 -> 00101, 9 -> 0001001. The last byte is filled with zeros.
"""

import sys
from array import array
from collections.abc import Iterable, Sequence
from typing import NamedTuple, Protocol


class Encode(Protocol):
    def __call__(self, numbers: Sequence[int], /) -> bytes: ...


class Decode(Protocol):
    def __call__(self, data: bytes, count: int, /) -> list[int]: ...


class Codec(NamedTuple):
    encode: Encode
    decode: Decode


class CodeError(Exception):
    """Bytes that do not hold the numbers they should."""


def _raw(data: array) -> array:
    if sys.byteorder == "big":
        data.byteswap()
    return data


def raw_encode(numbers: Sequence[int]) -> bytes:
    return _raw(array("I", numbers)).tobytes()


def raw_decode(data: bytes, count: int) -> list[int]:
    if len(data) != 4 * count:
        raise CodeError(f"{len(data)} bytes do not hold {count} numbers")
    return _raw(array("I", data)).tolist()


def vbyte_encode(numbers: Iterable[int]) -> bytes:
    out = bytearray()
    for number in numbers:
        if number < 128:
            out.append(number | 128)
            continue
        groups = [number & 127 | 128]
        number >>= 7
        while number:
            groups.append(number & 127)
            number >>= 7
        out.extend(reversed(groups))
    return bytes(out)


def vbyte_decode(data: bytes, count: int) -> list[int]:
    numbers: list[int] = []
    number = 0
    for byte in data:
        if byte < 128:
            number = number << 7 | byte
        else:
            numbers.append(number << 7 | byte & 127)
            number = 0
    if len(numbers) != count or number:
        raise CodeError(f"{len(numbers)} numbers found, {count} expected")
    return numbers


def gamma_encode(numbers: Iterable[int]) -> bytes:
    bits = "".join(
        f"{number:0{2 * number.bit_length() - 1}b}" for number in numbers
    )  # the zeros in front are the unary length
    bits += "0" * (-len(bits) % 8)
    return int(bits, 2).to_bytes(len(bits) // 8) if bits else b""


def gamma_decode(data: bytes, count: int) -> list[int]:
    bits = f"{int.from_bytes(data):0{8 * len(data)}b}" if data else ""
    numbers = []
    at = 0
    for _ in range(count):
        one = bits.find("1", at)
        end = 2 * one - at + 1
        if one < 0 or end > len(bits):
            raise CodeError(f"{len(numbers)} numbers found, {count} expected")
        numbers.append(int(bits[one:end], 2))
        at = end
    if len(bits) - at >= 8 or "1" in bits[at:]:
        raise CodeError(f"there is data after {count} numbers")
    return numbers


CODECS = {
    "vbyte": Codec(vbyte_encode, vbyte_decode),
    "gamma": Codec(gamma_encode, gamma_decode),
    "raw": Codec(raw_encode, raw_decode),
}
