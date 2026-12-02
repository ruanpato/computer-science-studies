"""The codes of the posting lists: known bytes, round trips and damaged data."""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ptindex.codes import CODECS, CodeError


class KnownBytes(unittest.TestCase):
    def test_vbyte(self):
        encode = CODECS["vbyte"].encode
        self.assertEqual(encode([5]).hex(), "85")
        self.assertEqual(encode([127, 128]).hex(), "ff0180")
        self.assertEqual(encode([824, 5, 214577]).hex(), "06b8850d0cb1")

    def test_gamma(self):
        encode = CODECS["gamma"].encode
        # 1 -> 1, 2 -> 010, 5 -> 00101, 9 -> 0001001, and one bit of 0 at the end
        bits = "1" + "010" + "00101" + "0001001"
        self.assertEqual(encode([1, 2, 5, 9]), int(bits, 2).to_bytes(2))

    def test_raw_is_little_endian_on_every_machine(self):
        self.assertEqual(CODECS["raw"].encode([1, 258]).hex(), "0100000002010000")


class RoundTrips(unittest.TestCase):
    def test_lists_of_every_size_come_back(self):
        rng = random.Random(105)
        lists = [
            [],
            [1],
            [1] * 17,
            [2**k for k in range(31)],
            [2**k - 1 for k in range(1, 32)],
        ]
        lists += [
            [rng.randint(1, 2 ** rng.randint(1, 31)) for _ in range(rng.randint(1, 60))]
            for _ in range(300)
        ]
        for name, codec in CODECS.items():
            for numbers in lists:
                with self.subTest(name, numbers=numbers[:5]):
                    encoded = codec.encode(numbers)
                    self.assertEqual(codec.decode(encoded, len(numbers)), numbers)

    def test_data_of_the_wrong_length_is_refused(self):
        numbers = [3, 300, 70000]
        for name, codec in CODECS.items():
            encoded = codec.encode(numbers)
            for data, count in (
                (encoded[:-1], 3),
                (encoded + encoded, 3),
                (encoded, 5),
            ):
                with self.subTest(name, count=count), self.assertRaises(CodeError):
                    codec.decode(data, count)


if __name__ == "__main__":
    unittest.main()
