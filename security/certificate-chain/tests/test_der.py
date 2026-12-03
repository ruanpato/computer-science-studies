"""The reader of DER: what it refuses, and the same elements as "openssl asn1parse"."""

import re
import unittest
from datetime import UTC, datetime

from authority import folder, openssl

from chain import der
from chain.certificate import blocks
from chain.der import Element, Malformed, Reader


def element(text: str) -> Element:
    reader = Reader(bytes.fromhex(text))
    found = reader.take()
    reader.end("the element")
    return found


class Encoding(unittest.TestCase):
    def refuses(self, text: str, why: str) -> None:
        with self.subTest(text), self.assertRaisesRegex(Malformed, why):
            element(text)

    def test_the_length(self) -> None:
        """A length has one right form, and never says more than what is there."""
        self.assertEqual(element("0403 616263").content, b"abc")
        self.assertEqual(len(element("0481 80" + "00" * 128).content), 128)
        self.refuses("04", "end before")
        self.refuses("0404 616263", "has 4 bytes, and there are 3")
        self.refuses("0480 6162 0000", "left open")
        self.refuses("0481 03 616263", "more bytes than it needs")
        self.refuses("0482 0080" + "00" * 128, "more bytes than it needs")
        self.refuses("0484 7fffffff 00", "larger than the file")
        self.refuses("0482 01", "larger than the file")
        self.refuses("1f8101 00", "more than one byte")
        self.refuses("0400 00", "after the end")

    def test_numbers(self) -> None:
        """An INTEGER is signed, and has no byte to spare."""
        for text, value in {"020100": 0, "02017f": 127, "02020080": 128, "020180": -128, "0202ff7f": -129}.items():
            self.assertEqual(der.integer(element(text)), value)
        for text in ("0200", "0202007f", "0202ff80"):
            with self.subTest(text), self.assertRaises(Malformed):
                der.integer(element(text))

    def test_identifiers(self) -> None:
        """The first two numbers of an OBJECT share one, which may be large only when the first is 2."""
        for text, value in {
            "0603 551d13": "2.5.29.19",
            "0603 883703": "2.999.3",
            "0609 2a864886f70d01010b": "1.2.840.113549.1.1.11",
            "0601 00": "0.0",
            "0601 27": "0.39",
        }.items():
            self.assertEqual(der.oid(element(text)), value)
        for text in ("0600", "0602 5580", "0603 558001"):
            with self.subTest(text), self.assertRaises(Malformed):
                der.oid(element(text))

    def test_values_with_one_form(self) -> None:
        """BOOLEAN has two values, and the bits of a BIT STRING that do not count are zero."""
        self.assertIs(der.boolean(element("0101ff")), True)
        self.assertEqual(der.bits(element("0302 0106")), (b"\x06", 1))
        for text, read in {
            "010101": der.boolean,
            "0100": der.boolean,
            "0300": der.bits,
            "0302 0801": der.bits,
            "0302 0107": der.bits,
            "0301 01": der.bits,
        }.items():
            with self.subTest(text), self.assertRaises(Malformed):
                read(element(text))

    def test_dates(self) -> None:
        """Two digits for the year mean 1950 to 2049, and four are for what comes after."""

        def date(tag: int, text: str) -> datetime:
            return der.time(Reader(der.encode(tag, text.encode())).take())

        self.assertEqual(date(der.UTC_TIME, "491231235959Z"), datetime(2049, 12, 31, 23, 59, 59, tzinfo=UTC))
        self.assertEqual(date(der.UTC_TIME, "500101000000Z"), datetime(1950, 1, 1, tzinfo=UTC))
        self.assertEqual(date(der.GENERALIZED_TIME, "20500101000000Z"), datetime(2050, 1, 1, tzinfo=UTC))
        for tag, text in (
            (der.GENERALIZED_TIME, "20491231235959Z"),
            (der.UTC_TIME, "260230000000Z"),
            (der.UTC_TIME, "2601010000Z"),
            (der.UTC_TIME, "260101000000+0100"),
            (der.UTC_TIME, "26010100000 Z"),
            (der.OCTET_STRING, "260101000000Z"),
        ):
            with self.subTest(text), self.assertRaises(Malformed):
                date(tag, text)

    def test_elements_inside_elements(self) -> None:
        """The walk stops when there are too many inside each other."""
        data = b""
        for _ in range(der.DEEPEST):
            data = der.encode(der.SEQUENCE, data)
        self.assertEqual(len(der.elements(data)), der.DEEPEST)
        with self.assertRaisesRegex(Malformed, "inside each other"):
            der.elements(der.encode(der.SEQUENCE, der.encode(der.SEQUENCE, data)))

    def test_the_same_elements_as_openssl(self) -> None:
        """Each element is where "openssl asn1parse" says, with the same sizes and tags."""
        files = sorted(path for path in folder().iterdir() if path.suffix in (".crt", ".crl"))
        self.assertGreater(len(files), 25)
        for path in files:
            label = "X509 CRL" if path.suffix == ".crl" else "CERTIFICATE"
            with self.subTest(path.name):
                data = blocks(path.read_bytes(), label)[0]
                parsed = openssl("asn1parse", "-inform", "DER", data=data).decode()
                expected = re.findall(
                    r"^ *(\d+):d=(\d+) +hl=(\d+) l= *(\d+) (?:cons|prim): (.*?) *(?::.*|\[HEX DUMP\].*)?$",
                    parsed,
                    flags=re.MULTILINE,
                )
                found = [
                    (
                        *(str(number) for number in (item.start, depth, item.header, len(item.content))),
                        re.sub(r"^\[(\d+)\]$", r"cont [ \1 ]", der.name_of(item.tag)),
                    )
                    for depth, item in der.elements(data)
                ]
                self.assertEqual([tuple(item) for item in expected], found)


if __name__ == "__main__":
    unittest.main()
