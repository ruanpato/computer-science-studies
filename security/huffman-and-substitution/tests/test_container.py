"""The .huf file: its bytes worked out by hand, round trips, and damaged files."""

import random
import unittest
import zlib
from pathlib import Path

from coding.container import (
    FormatError,
    compress,
    decompress,
    read_header,
    varint,
)
from coding.huffman import canonical_codes

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "pamonha-affair.txt"


def decode_with_a_dictionary(blob: bytes) -> bytes:
    """Another decoder, the plainest one: read bits until they are a code of the table."""
    header = read_header(blob)
    lengths = [i for i, count in enumerate(header.per_length, 1) for _ in range(count)]
    symbol_of = {
        code: symbol
        for symbol, code in canonical_codes(
            dict(zip(header.symbols, lengths, strict=True))
        ).items()
    }
    text, code = bytearray(), ""
    for bit in "".join(f"{byte:08b}" for byte in blob[header.length :]):
        code += bit
        if code in symbol_of and len(text) < header.size:
            text.append(symbol_of[code])
            code = ""
    return bytes(text)


class Format(unittest.TestCase):
    def test_the_bytes_of_capivara(self):
        """A=00 V=01 C=100 I=101 P=110 R=111, and CAPIVARA is 100 00 110 101 01 00 111 00."""
        checksum = zlib.crc32(b"CAPIVARA").to_bytes(4)
        table = (
            bytes([3, 0, 2, 4]) + b"AVCIPR"
        )  # longest 3; none of 1 bit, two of 2, four of 3
        payload = bytes([0b10000110, 0b10101001, 0b11000000])
        self.assertEqual(
            compress(b"CAPIVARA"), b"HUF1" + bytes([8]) + checksum + table + payload
        )

    def test_the_empty_file_is_only_the_first_three_fields(self):
        self.assertEqual(compress(b""), b"HUF1\x00\x00\x00\x00\x00")
        self.assertEqual(decompress(compress(b"")), b"")

    def test_a_single_symbol_takes_one_bit_each_time(self):
        blob = compress(b"Z" * 1000)
        self.assertEqual(len(blob) - read_header(blob).length, 125)
        self.assertEqual(decompress(blob), b"Z" * 1000)

    def test_varints_put_7_bits_in_each_byte(self):
        self.assertEqual(varint(127), b"\x7f")
        self.assertEqual(varint(300), b"\xac\x02")


class RoundTrip(unittest.TestCase):
    def test_300_random_files_come_back(self):
        source = random.Random(1952)
        for _ in range(300):
            alphabet = source.sample(range(256), source.randint(1, 256))
            weights = [source.paretovariate(0.8) for _ in alphabet]
            data = bytes(source.choices(alphabet, weights, k=source.randint(0, 600)))
            blob = compress(data)
            self.assertEqual(decompress(blob), data)
            self.assertEqual(decode_with_a_dictionary(blob), data)

    def test_a_file_larger_than_the_chunk_of_the_encoder(self):
        data = SAMPLE.read_bytes() * 70
        self.assertGreater(len(data), 2 * (1 << 16))
        self.assertEqual(decompress(compress(data)), data)

    def test_every_byte_once(self):
        data = bytes(range(256))
        self.assertEqual(decompress(compress(data)), data)

    def test_the_sample_shrinks(self):
        data = SAMPLE.read_bytes()
        self.assertLess(len(compress(data)), 0.65 * len(data))
        self.assertEqual(decompress(compress(data)), data)


class Damaged(unittest.TestCase):
    def setUp(self):
        self.data = SAMPLE.read_bytes()[:400]
        self.blob = compress(self.data)

    def refused(self, blob: bytes, words: str) -> None:
        with self.assertRaisesRegex(FormatError, words):
            decompress(blob)

    def test_every_cut_is_refused(self):
        for end in range(len(self.blob)):
            with self.assertRaises(FormatError):
                decompress(self.blob[:end])

    def test_a_changed_bit_never_gives_another_text(self):
        for position in range(8 * len(self.blob)):
            blob = bytearray(self.blob)
            blob[position // 8] ^= 0x80 >> position % 8
            with self.assertRaises(FormatError):
                decompress(bytes(blob))

    def test_random_bytes_are_refused_without_any_other_error(self):
        source = random.Random(7)
        for _ in range(500):
            with self.assertRaises(FormatError):
                decompress(b"HUF1" + source.randbytes(source.randint(0, 60)))

    def test_something_after_the_end_is_refused(self):
        self.refused(self.blob + b"\x00", "after the end")
        self.refused(compress(b"") + b"!", "after the end")

    def test_a_huge_size_is_refused_before_decoding(self):
        blob = b"HUF1" + varint(2**60) + bytes(4) + bytes([1, 1]) + b"Z" + bytes(10)
        self.refused(blob, "ends before the text does")

    def test_tables_that_are_not_a_code_are_refused(self):
        start = b"HUF1\x01" + bytes(4)
        self.refused(start + bytes([0]), "longest code")
        self.refused(start + bytes([1, 0]), "cannot have 0 symbols")
        self.refused(start + bytes([1, 2]) + b"AA\x00", "same symbol twice")
        self.refused(start + bytes([1, 3]) + b"ABC\x00", "complete prefix code")
        self.refused(start + bytes([2, 1, 1]) + b"AB\x00", "complete prefix code")


if __name__ == "__main__":
    unittest.main()
