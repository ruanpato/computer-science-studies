"""Coherence: cases worked by hand, and the sliding windows against a slow count."""

import math
import random
import unittest
from itertools import combinations

from newstopics.coherence import (
    document_counts,
    npmi_coherence,
    pair_npmi,
    umass_coherence,
    window_counts,
)
from newstopics.documents import Document


def document(*parts: str) -> Document:
    return Document(1, "2031-01-06T09:30", tuple(tuple(p.split()) for p in parts))


class Windows(unittest.TestCase):
    def test_by_hand(self) -> None:
        # Windows of 3: "duck steam duck", "steam duck towel", "duck towel rind".
        counts = window_counts(
            [document("duck steam duck towel rind")], ["duck", "steam", "towel"], 3
        )
        self.assertEqual(counts.total, 3)
        self.assertEqual(
            [counts.single(w) for w in ("duck", "steam", "towel")], [3, 2, 2]
        )
        self.assertEqual(counts.pair("duck", "steam"), 2)
        self.assertEqual(counts.pair("steam", "towel"), 1)
        self.assertEqual(counts.pair("towel", "steam"), 1)

    def test_a_short_field_is_one_window_and_an_empty_one_none(self) -> None:
        counts = window_counts(
            [document("duck steam", "", "towel")], ["duck", "steam", "towel"], 10
        )
        self.assertEqual(counts.total, 2)
        self.assertEqual(counts.pair("duck", "steam"), 1)
        self.assertEqual(counts.pair("duck", "towel"), 0)

    def test_the_same_as_listing_every_window(self) -> None:
        rng = random.Random(102)
        words = list("abcdef")
        for size in (1, 2, 3, 7, 10):
            documents = [
                Document(
                    i,
                    "",
                    tuple(
                        tuple(rng.choices("abcdefgh", k=rng.randint(0, 15)))
                        for _ in range(2)
                    ),
                )
                for i in range(12)
            ]
            listed = [
                set(part[s : s + size])
                for d in documents
                for part in d.parts
                if part
                for s in range(max(len(part) - size, 0) + 1)
            ]
            counts = window_counts(documents, words, size)
            self.assertEqual(counts.total, len(listed))
            for word in words:
                self.assertEqual(counts.single(word), sum(word in w for w in listed))
            for a, b in combinations(words, 2):
                both = sum(a in w and b in w for w in listed)
                self.assertEqual(counts.pair(a, b), both, (a, b, size))


# Windows of 2 over four fields of two words: {a b}, {a b}, {c d}, {a c}.
FOUR = [document("a b"), document("a b"), document("c d"), document("a c")]


class Coherence(unittest.TestCase):
    def test_npmi_of_three_words_by_hand(self) -> None:
        counts = window_counts(FOUR, "abcd", 2)
        ab = math.log((2 / 4) / ((3 / 4) * (2 / 4))) / -math.log(2 / 4)
        ac = math.log((1 / 4) / ((3 / 4) * (2 / 4))) / -math.log(1 / 4)
        bc = -1.0
        self.assertAlmostEqual(npmi_coherence("abc", counts), (ab + ac + bc) / 3)
        self.assertAlmostEqual(ab, 0.4150, places=4)
        self.assertAlmostEqual(ac, -0.2925, places=4)

    def test_umass_of_three_words_by_hand(self) -> None:
        # Documents that hold a: 3, b: 2, c: 2; a and b: 2, a and c: 1, b and c: 0.
        counts = document_counts(FOUR, "abc")
        expected = (math.log(3 / 3) + math.log(2 / 3) + math.log(1 / 2)) / 3
        self.assertAlmostEqual(umass_coherence("abc", counts), expected)

    def test_the_scale_of_a_pair(self) -> None:
        self.assertEqual(pair_npmi(0, 5, 5, 100), -1.0)
        self.assertAlmostEqual(pair_npmi(1, 10, 10, 100), 0.0)
        self.assertAlmostEqual(pair_npmi(5, 5, 5, 100), 1.0)
        self.assertEqual(pair_npmi(7, 7, 7, 7), 1.0)

    def test_words_that_come_together_beat_words_that_do_not(self) -> None:
        counts = window_counts(FOUR, "abcd", 2)
        self.assertGreater(npmi_coherence("ab", counts), npmi_coherence("bc", counts))


if __name__ == "__main__":
    unittest.main()
