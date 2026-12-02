"""The worked examples of the concept note, in both languages, are what the program computes."""

import re
import unittest

import numpy as np

from newstopics.coherence import npmi_coherence, pair_npmi, window_counts
from newstopics.documents import Document
from newstopics.paths import WORK
from newstopics.phrases import npmi

NOTES = [
    WORK.parent / "notes" / "topic-models.md",
    WORK.parent / "notes" / "topic-models.pt-BR.md",
]


def texts() -> list[str]:
    """Each note, with a decimal point in both languages."""
    return [
        re.sub(r"(\d)(?:,|\{,\})(\d)", r"\1.\2", path.read_text(encoding="utf-8"))
        if "pt-BR" in path.name
        else path.read_text(encoding="utf-8")
        for path in NOTES
    ]


class WorkedExamples(unittest.TestCase):
    def test_the_bigram(self) -> None:
        self.assertAlmostEqual(npmi(2, 2, 4, 16), 2 / 3)
        for text in texts():
            self.assertIn(r"2 / 3 \approx 0.667", text)

    def test_the_draw_of_one_token(self) -> None:
        weights = np.array([2.5 * 3.1 / 5.2, 1.5 * 0.1 / 3.2])
        expected = [
            (f"{w:.4f}", f"{p:.4f}")
            for w, p in zip(weights, weights / weights.sum(), strict=True)
        ]
        for text in texts():
            rows = re.findall(
                r"^\| [12] \| .* \| ([\d.]+) \| ([\d.]+) \|$", text, re.MULTILINE
            )
            self.assertEqual(rows, expected)

    def test_the_coherence_of_three_words(self) -> None:
        documents = [
            Document(i, "", (tuple(text.split()),))
            for i, text in enumerate(("a b", "a b", "c d", "a c"))
        ]
        counts = window_counts(documents, "abc", 10)
        expected = [
            (a, b, f"{self.value(counts, a, b):.4f}") for a, b in ("ab", "ac", "bc")
        ]
        mean = f"{npmi_coherence('abc', counts):.4f}"
        for text in texts():
            rows = re.findall(
                r"^\| ([abc]) ([abc]) \| .* \| (-?[\d.]+) \|$", text, re.MULTILINE
            )
            self.assertEqual(rows, expected)
            self.assertIn(f"${mean}$", text)

    @staticmethod
    def value(counts, a: str, b: str) -> float:
        return pair_npmi(
            counts.pair(a, b), counts.single(a), counts.single(b), counts.total
        )


if __name__ == "__main__":
    unittest.main()
