"""The blind session: what is written, what is hidden and how the marks are counted."""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from synthesis import data, listening
from synthesis.engines import Speech
from synthesis.siblings import wav


class Session(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        loud = Speech(0.9 * np.sin(np.arange(8000)), 16_000)
        quiet = Speech(0.1 * np.sin(np.arange(8000)), 16_000)
        self.voices = {"loud": [loud] * 4, "quiet": [quiet] * 4}
        self.count = listening.prepare(self.voices, [0, 2, 3], self.folder, seed=1)
        self.key = json.loads((self.folder / listening.KEY).read_text("utf-8"))

    def fill(self, mark) -> Path:
        path = self.folder / listening.SHEET
        with path.open("w", newline="", encoding="utf-8") as file:
            rows = [[label, *mark(label)] for label in self.key]
            csv.writer(file).writerows([["file", *listening.QUESTIONS], *rows])
        return path

    def test_every_voice_says_every_chosen_sentence_once(self):
        pairs = sorted((v["engine"], v["sentence"]) for v in self.key.values())
        expected = [(n, k) for n in ("loud", "quiet") for k in (1, 3, 4)]
        self.assertEqual((self.count, pairs), (6, expected))

    def test_the_level_does_not_tell_the_voices_apart(self):
        """Every file has the same peak, or the loudest voice would be known by that."""
        peaks = {
            round(float(np.abs(wav.read(self.folder / f"{label}.wav").mono()).max()), 2)
            for label in self.key
        }
        self.assertEqual(peaks, {listening.PEAK})

    def test_the_order_is_drawn(self):
        order = [v["engine"] for v in self.key.values()]
        self.assertNotEqual(order, sorted(order))

    def test_the_marks_go_back_to_the_voices(self):
        path = self.fill(
            lambda label: (5, 4) if self.key[label]["engine"] == "loud" else (2, 1)
        )
        marks = listening.tally(path, self.folder / listening.KEY)
        self.assertEqual(marks["loud"], {"understood": [5] * 3, "natural": [4] * 3})
        self.assertEqual(marks["quiet"], {"understood": [2] * 3, "natural": [1] * 3})

    def test_an_unfinished_or_impossible_mark_names_the_file(self):
        for bad in ("", "6", "good"):
            path = self.fill(lambda label, bad=bad: (3, bad if label == "004" else 3))
            with self.assertRaisesRegex(data.DataError, "004 needs a mark from 1 to 5"):
                listening.tally(path, self.folder / listening.KEY)

    def test_mean_and_standard_error(self):
        """The marks 2, 4 and 3 have mean 3 and standard deviation 1."""
        mean, error = listening.summary([2, 4, 3])
        self.assertEqual(mean, 3)
        self.assertAlmostEqual(error, 1 / 3**0.5)
        self.assertEqual(listening.summary([4]), (4, 0.0))


if __name__ == "__main__":
    unittest.main()
