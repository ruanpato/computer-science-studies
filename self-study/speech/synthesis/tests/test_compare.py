"""The comparison: voices and recognisers joined, and the rules of spelling against eSpeak NG."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from fakes import TEXTS, Parrot, Whistle

from synthesis import batch, compare, data, engines
from synthesis.siblings import wer


class Comparison(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def test_the_comparison_joins_voices_and_recognisers(self):
        """The parrot always says the first sentence: no error in it, and only errors in the second."""
        batch.write(Whistle(), TEXTS, self.folder / "whistle")
        parrot = Parrot("o pato pediu um café")
        results = compare.run(["whistle"], [parrot], self.folder)
        (scored,) = compare.scores(results, "parrot", "numbers")
        self.assertEqual([c.errors for c in scored.counts], [0, 5])
        self.assertEqual(results["engines"][0]["problems"], [[], []])
        # The recogniser gets the common format, with the silence on both sides.
        heard = parrot.heard[0]
        self.assertAlmostEqual(
            heard.seconds, 0.08 * len(TEXTS[0]) + 2 * compare.MARGIN, 2
        )
        self.assertLess(np.max(np.abs(heard.floats[:4000])), 0.01)

    def test_voices_that_said_other_sentences_are_not_compared(self):
        batch.write(Whistle(), TEXTS, self.folder / "whistle")
        batch.write(Whistle(), TEXTS[:1], self.folder / "old")
        with self.assertRaisesRegex(data.DataError, "other sentences"):
            compare.run(["whistle", "old"], [], self.folder)


# Counts how many times eSpeak NG starts in a process of its own, where nothing has used it yet.
STARTS = """
import sys
from piper import espeakbridge
from synthesis import engines
starts, start = [], espeakbridge.initialize
espeakbridge.initialize = lambda folder: (starts.append(folder), start(folder))
for step in sys.argv[1:]:
    if step == "phones":
        engines.espeak_phones("O pato pediu um café.")
    else:
        engines.load("piper").synthesise("O pato pediu um café.")
print(len(starts))
"""


class AgainstESpeak(unittest.TestCase):
    def assert_one_start(self, *steps: str) -> None:
        found = subprocess.run(
            [sys.executable, "-c", STARTS, *steps],
            check=False,
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            (found.returncode, found.stdout.strip()), (0, "1"), found.stderr
        )

    def test_espeak_starts_once_for_many_texts(self):
        """A second start in the same process may give wrong phones or end it."""
        try:
            engines.espeak_phones("oi")
        except engines.MissingEngine as error:
            self.skipTest(str(error))
        self.assert_one_start("phones", "phones")

    def test_the_rules_and_piper_share_one_espeak(self):
        """One start, whoever needs eSpeak NG first."""
        try:
            engines.load("piper")
        except (data.DataError, engines.MissingEngine) as error:
            self.skipTest(str(error))
        for steps in (("voice", "phones", "voice"), ("phones", "voice", "phones")):
            with self.subTest(steps=steps):
                self.assert_one_start(*steps)

    def test_the_rules_agree_with_espeak(self):
        """At most 3 in 100 phones of the twenty sentences differ from those of eSpeak NG."""
        try:
            engines.espeak_phones("oi")
        except engines.MissingEngine as error:
            self.skipTest(str(error))
        counts = [wer.count(compare.phone_steps(text)) for text in data.sentences()]
        total = wer.total(counts)
        self.assertGreater(total.reference, 600)
        self.assertLess(total.rate, 0.03)


if __name__ == "__main__":
    unittest.main()
