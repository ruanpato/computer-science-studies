"""Reads DER, the encoding of certificates: each element is a tag, a length and a content, and may hold other elements.

DER has one way to write each value, and this reader refuses the others. A certificate comes from a stranger, so nothing
here trusts a length, and whoever reads says what it expects before it reads.
"""

from datetime import UTC, datetime
from typing import NamedTuple

LONGEST = 1 << 16  # a certificate has one or two thousand bytes; a list of revoked ones may have more
DEEPEST = 32  # for the walk of elements()

BOOLEAN, INTEGER, BIT_STRING, OCTET_STRING, NULL, OBJECT = 0x01, 0x02, 0x03, 0x04, 0x05, 0x06
UTC_TIME, GENERALIZED_TIME = 0x17, 0x18
SEQUENCE, SET = 0x30, 0x31

TAGS = {
    BOOLEAN: "BOOLEAN",
    INTEGER: "INTEGER",
    BIT_STRING: "BIT STRING",
    OCTET_STRING: "OCTET STRING",
    NULL: "NULL",
    OBJECT: "OBJECT",
    0x0A: "ENUMERATED",
    0x0C: "UTF8STRING",
    0x13: "PRINTABLESTRING",
    0x14: "T61STRING",
    0x16: "IA5STRING",
    UTC_TIME: "UTCTIME",
    GENERALIZED_TIME: "GENERALIZEDTIME",
    0x1E: "BMPSTRING",
    SEQUENCE: "SEQUENCE",
    SET: "SET",
}
TEXTS = {0x0C: "utf-8", 0x13: "ascii", 0x14: "latin-1", 0x16: "ascii", 0x1E: "utf-16-be"}


class Malformed(ValueError):
    """The bytes are not what they should be. The message says where, counting from the start of the file."""


def name_of(tag: int) -> str:
    """The name of a tag. Those from 0x80 up mean what the place where they are says: [0], [1] and so on."""
    return TAGS.get(tag) or (f"[{tag & 0x1F}]" if tag & 0xC0 == 0x80 else f"the tag 0x{tag:02x}")


class Element(NamedTuple):
    tag: int
    start: int  # where the tag is, from the start of the file
    header: int  # how many bytes the tag and the length take
    data: bytes  # the tag, the length and the content

    @property
    def content(self) -> bytes:
        return self.data[self.header :]

    def inside(self) -> "Reader":
        return Reader(self.content, self.start + self.header)

    def wrong(self, problem: str) -> Malformed:
        return Malformed(f"byte {self.start}: {problem}")


class Reader:
    """Takes the elements of some bytes, one after the other."""

    def __init__(self, data: bytes, start: int = 0) -> None:
        self.data, self.start, self.at = data, start, 0

    def wrong(self, problem: str) -> Malformed:
        return Malformed(f"byte {self.start + self.at}: {problem}")

    def more(self) -> bool:
        return self.at < len(self.data)

    def end(self, what: str) -> None:
        if self.more():
            raise self.wrong(f"there is something after the end of {what}")

    def take(self) -> Element:
        """The next element, whatever its tag is."""
        data, at = self.data, self.at
        left = len(data) - at
        if left < 2:
            raise self.wrong("the bytes end before an element does")
        tag, length, header = data[at], data[at + 1], 2
        if tag & 0x1F == 0x1F:
            raise self.wrong("tags of more than one byte are not read here")
        if length >= 0x80:  # the length takes the next length - 128 bytes
            size = length - 0x80
            if size == 0:
                raise self.wrong("the length is left open, which DER does not allow")
            if size > 3 or left < 2 + size:
                raise self.wrong("the length is larger than the file")
            length, header = int.from_bytes(data[at + 2 : at + 2 + size]), 2 + size
            if length < 0x80 or length >> (8 * (size - 1)) == 0:
                raise self.wrong("the length takes more bytes than it needs, which DER does not allow")
        if header + length > left:
            raise self.wrong(f"the element says that it has {length} bytes, and there are {left - header}")
        self.at += header + length
        return Element(tag, self.start + at, header, data[at : self.at])

    def expect(self, tag: int, what: str) -> Element:
        """The next element, which has to have this tag."""
        if not self.more():
            raise self.wrong(f"{what} is missing")
        element = self.take()
        if element.tag != tag:
            raise element.wrong(f"{what} has to be {name_of(tag)}, and there is {name_of(element.tag)} there")
        return element

    def optional(self, tag: int) -> Element | None:
        """The next element if it has this tag."""
        return self.take() if self.more() and self.data[self.at] == tag else None


def integer(element: Element) -> int:
    content = element.content
    if not content:
        raise element.wrong("an INTEGER needs at least one byte")
    if len(content) > 1 and content[0] in (0x00, 0xFF) and content[0] >> 7 == content[1] >> 7:
        raise element.wrong("the INTEGER has a byte that it does not need, which DER does not allow")
    return int.from_bytes(content, signed=True)


def boolean(element: Element) -> bool:
    if element.content not in (b"\x00", b"\xff"):
        raise element.wrong("in DER, a BOOLEAN is the byte 0x00 or 0xff")
    return element.content == b"\xff"


def bits(element: Element) -> tuple[bytes, int]:
    """The bytes of a BIT STRING, and how many bits of the last one do not count. Those have to be zero."""
    if not element.content or element.content[0] > 7 or (element.content[0] and len(element.content) == 1):
        raise element.wrong("the BIT STRING has to start with the number of bits that do not count, from 0 to 7")
    unused, content = element.content[0], element.content[1:]
    if unused and content[-1] & ((1 << unused) - 1):
        raise element.wrong("the bits of the BIT STRING that do not count have to be zero")
    return content, unused


def oid(element: Element) -> str:
    """An object identifier, such as 2.5.29.19. Each number comes in groups of 7 bits, and the first two share one."""
    content = element.content
    if not content or content[-1] & 0x80:
        raise element.wrong("the OBJECT ends in the middle of a number")
    numbers, number = [], 0
    for position, byte in enumerate(content):
        if number == 0 and byte == 0x80 and (position == 0 or not content[position - 1] & 0x80):
            raise element.wrong("a number of the OBJECT has a byte that it does not need")
        number = number << 7 | byte & 0x7F
        if not byte & 0x80:
            numbers.append(number)
            number = 0
    first = min(numbers[0] // 40, 2)
    return ".".join(map(str, [first, numbers[0] - 40 * first, *numbers[1:]]))


def time(element: Element) -> datetime:
    """A date of a certificate: two digits for the year until 2049, and four from 2050 on, always in UTC."""
    if element.tag not in (UTC_TIME, GENERALIZED_TIME):
        raise element.wrong(f"a date has to be UTCTIME or GENERALIZEDTIME, and there is {name_of(element.tag)} there")
    text = element.content.decode("ascii", "replace")
    digits = 12 if element.tag == UTC_TIME else 14
    if len(text) != digits + 1 or not (text[:-1].isascii() and text[:-1].isdigit()) or text[-1] != "Z":
        raise element.wrong(f"the date {text!r} has to be {digits} digits and a Z")
    if element.tag == UTC_TIME:
        text = ("19" if text[0] >= "5" else "20") + text
    elif text < "2050":
        raise element.wrong(f"the date {text!r} is before 2050, and has to be UTCTIME")
    try:
        return datetime.strptime(text, "%Y%m%d%H%M%SZ").replace(tzinfo=UTC)
    except ValueError:
        raise element.wrong(f"the date {text!r} does not exist") from None


def text(element: Element) -> str:
    if element.tag not in TEXTS:
        raise element.wrong(f"a text was expected, and there is {name_of(element.tag)} there")
    try:
        return element.content.decode(TEXTS[element.tag])
    except UnicodeDecodeError:
        raise element.wrong(f"the {name_of(element.tag)} has bytes that are not letters of it") from None


def elements(data: bytes) -> list[tuple[int, Element]]:
    """Every element with how deep it is, for whoever wants to see the whole file."""
    found: list[tuple[int, Element]] = []

    def walk(reader: Reader, depth: int) -> None:
        if depth > DEEPEST:
            raise reader.wrong(f"there are more than {DEEPEST} elements inside each other")
        while reader.more():
            element = reader.take()
            found.append((depth, element))
            if element.tag & 0x20:  # this bit says that the content is made of elements
                walk(element.inside(), depth + 1)

    walk(Reader(data), 0)
    return found


def encode(tag: int, *contents: bytes) -> bytes:
    """Writes one element. Only a signature needs it, which compares with what it should be."""
    content = b"".join(contents)
    if len(content) < 0x80:
        return bytes([tag, len(content)]) + content
    size = len(content).to_bytes((len(content).bit_length() + 7) // 8)
    return bytes([tag, 0x80 | len(size)]) + size + content
