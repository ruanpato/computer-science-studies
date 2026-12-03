"""The terminal interface from end to end, in a temporary folder."""

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WORK))

from synthesis import batch, cli, data, engines
from synthesis.siblings import wav

EXPECTED = Path(__file__).resolve().parent / "expected"


def call(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stderr(io.StringIO()):
        status = cli.main(argv, out)
    return status, out.getvalue()


class Commands(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        patch = mock.patch.object(data, "VOICES", self.folder / "voices")
        patch.start()
        self.addCleanup(patch.stop)

    def voice(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(batch.script("bip-bop", []), 0)

    def test_phones(self):
        """The phones of a sentence are those of the expected file."""
        status, text = call("phones", "Amanhã o papagaio vai ensinar tabuada ao gato.")
        self.assertEqual(status, 0)
        self.assertEqual(text, (EXPECTED / "phones.txt").read_text("utf-8"))

    def test_score(self):
        """The tables of an invented comparison are those of the expected file."""
        path = WORK / "samples" / "invented.json"
        status, text = call("score", str(path), "--worst", "1")
        self.assertEqual(status, 0)
        self.assertEqual(text, (EXPECTED / "score-invented.txt").read_text("utf-8"))

    def test_speak_reads_a_file(self):
        """Two paragraphs become one WAV file, longer than the sentences because of the silences."""
        path = self.folder / "bedtime.txt"
        path.write_text("Oi, pato. Faltou luz.\n\nBoa noite!\n", encoding="utf-8")
        out = self.folder / "story" / "bedtime.wav"
        status, text = call("speak", str(path), "--out", str(out))
        self.assertEqual(status, 0, text)
        robot = engines.load("bip-bop")
        alone = sum(
            robot.synthesise(t).seconds
            for t in ("Oi, pato.", "Faltou luz.", "Boa noite!")
        )
        silence = 3 * cli.BETWEEN + 2 * (cli.PARAGRAPH - cli.BETWEEN)
        self.assertAlmostEqual(wav.read(out).duration, alone + silence, 2)

    def test_compare_without_recognisers(self):
        self.voice()
        out = self.folder / "compare.json"
        status, text = call("compare", "--recogniser", "none", "--out", str(out))
        self.assertEqual(status, 0, text)
        self.assertIn("20 of 20", text)
        self.assertEqual(len(json.loads(out.read_text("utf-8"))["references"]), 20)

    def test_spectrogram(self):
        self.voice()
        status, text = call("spectrogram", "5")
        self.assertEqual(status, 0)
        self.assertIn("bip-bop, ", text)
        if importlib.util.find_spec("matplotlib") is None:
            self.skipTest("matplotlib is not installed")
        path = self.folder / "five.svg"
        self.assertEqual(call("spectrogram", "5", "--svg", str(path))[0], 0)
        self.assertIn("<svg", path.read_text("utf-8"))

    def test_a_blind_session_is_not_overwritten(self):
        self.voice()
        folder = str(self.folder / "blind")
        self.assertEqual(call("blind", "--sentences", "2", "--out", folder)[0], 0)
        status, text = call("blind", "--out", folder)
        self.assertEqual(status, 2)
        self.assertIn("finish it", text)
        self.assertEqual(call("tally", folder)[0], 2)

    def test_errors_say_what_to_do(self):
        """Each mistake ends with status 2 and a sentence, not with a traceback."""
        for argv, words in (
            (("compare",), "Run a script"),
            (("spectrogram", "99"), "from 1 to 20"),
            (("speak", "nowhere.txt"), "no such file"),
            (("score", "nowhere.json"), "no such file"),
            (("tally", str(self.folder)), "prepares a session"),
        ):
            with self.subTest(argv=argv):
                status, text = call(*argv)
                self.assertEqual(status, 2)
                self.assertIn(words, text)

    def gtts(self, *argv: str, package: str = "") -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "scripts/gtts_voice.py", *argv],
            cwd=WORK,
            capture_output=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1", "PYTHONPATH": package},
            check=False,
        )

    def test_gtts_sends_nothing_without_the_option(self):
        """The script shows the sentences and stops; it does not even need gTTS to be installed."""
        found = self.gtts()
        self.assertEqual(found.returncode, 0)
        self.assertIn("Nothing was sent", found.stdout)
        self.assertIn(data.sentences()[0], found.stdout)

    def test_gtts_stops_at_the_first_error(self):
        """With a package that plays the part of gTTS and loses its line, the script ends without run.json."""
        package = self.folder / "gtts"
        package.mkdir()
        (package / "__init__.py").write_text(
            "class gTTSError(Exception): pass\n"
            "class gTTS:\n"
            "    def __init__(self, text, lang, tld): pass\n"
            "    def save(self, path): raise gTTSError('the line is busy')\n",
            encoding="utf-8",
        )
        out = self.folder / "busy"
        found = self.gtts("--send", "--out", str(out), package=str(self.folder))
        self.assertEqual(found.returncode, 2, found.stderr)
        self.assertIn("the line is busy", found.stdout)
        self.assertFalse((out / batch.RUN).exists())

    def test_demo(self):
        """The scripted session passes, whatever is in data/."""
        status, text = call("demo")
        self.assertEqual(status, 0, text)
        self.assertNotIn("FAILED", text)


if __name__ == "__main__":
    unittest.main()
