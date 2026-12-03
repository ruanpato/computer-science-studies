"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from recognition import data, recognisers
from recognition.cli import main
from recognition.demo import play
from recognition.recognisers import Segment, Transcript
from recognition.siblings import wav
from recognition.terminal import Style, table

EXPECTED = Path(__file__).resolve().parent / "expected"


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Echo:
    """A recogniser that says how long the recording was."""

    threads = 1
    load_seconds = 0.0

    def __init__(self, name: str) -> None:
        self.name = name

    def transcribe(self, heard) -> Transcript:
        text = f"ouvi {heard.seconds:.1f} s"
        return Transcript(self.name, (Segment(0, heard.seconds, text),), 2.0, 0.5)


class Texts(unittest.TestCase):
    def assert_expected(self, name: str, *argv: str) -> None:
        status, text = run(*argv)
        self.assertEqual(status, 0, text)
        self.assertEqual(text, (EXPECTED / name).read_text(encoding="utf-8"))

    def test_the_invented_comparison_is_scored_as_expected(self) -> None:
        """A saved comparison gives its three tables and the worst sentences without any model."""
        path = str(data.WORK / "samples" / "invented.json")
        self.assert_expected("score-invented.txt", "score", path, "--worst", "2")

    def test_wer_shows_the_alignment_and_the_counts(self) -> None:
        """The digit and the spelled number are the same word, so only three errors are left."""
        said, written = "A capivara atrasou 2 ônibus", "capivara atrasou dois bondes já"
        self.assert_expected("wer.txt", "wer", said, written)

    def test_wer_without_reference_words_has_no_rate(self) -> None:
        status, text = run("wer", "...", "obrigado")
        self.assertEqual(status, 0)
        self.assertIn("WER: undefined", text)

    def test_normalise_shows_every_level(self) -> None:
        self.assert_expected(
            "normalise.txt", "normalise", "Olá! Dona Zuleica pesou 2 avós: 112 kg."
        )


class Recordings(unittest.TestCase):
    def test_transcribe_reads_any_wav_file(self) -> None:
        """A stereo file at 44.1 kHz reaches the recogniser with its length kept."""
        with tempfile.TemporaryDirectory() as folder:
            path = wav.write(Path(folder) / "a.wav", 44_100, np.zeros((88_200, 2)))
            with mock.patch.object(recognisers, "load", lambda name, _: Echo(name)):
                status, text = run("transcribe", str(path), "--model", "vosk-small")
                self.assertEqual(status, 0, text)
                self.assertIn("real-time factor 0.250", text)
                self.assertIn("0.00 to   2.00 s  ouvi 2.0 s", text)
                status, text = run("transcribe", str(path), "--json")
        found = json.loads(text)
        self.assertEqual([t["recogniser"] for t in found], list(data.MODELS))
        self.assertEqual(found[0]["segments"][0]["text"], "ouvi 2.0 s")

    def test_wrong_inputs_say_what_to_do(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            song = Path(folder) / "song.wav"
            song.write_bytes(b"ID3 not a WAV file at all")
            for argv, message in (
                (("transcribe", "nowhere.wav"), "no such file"),
                (("transcribe", str(song)), "song.wav: the file starts with"),
                (("score", "nowhere.json"), "'compare' writes one"),
            ):
                with self.subTest(argv=argv):
                    status, text = run(*argv)
                    self.assertEqual(status, 2)
                    self.assertIn(message, text)

    def test_without_the_data_the_commands_say_how_to_fetch_it(self) -> None:
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(data, "ROOT", Path(folder)),
        ):
            for argv in (("compare",), ("transcribe", "fleurs:1")):
                status, text = run(*argv)
                self.assertEqual(status, 2)
                self.assertIn("uv run tools/fetch_dataset.py", text)
            status, text = run("list")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("not fetched"), 5)


class Looks(unittest.TestCase):
    def test_colours_do_not_move_the_columns(self) -> None:
        style = Style(True)
        rows = table(["a", "b"], [[style.bold("xx"), style.red("1")], ["y", "22"]])
        self.assertEqual(rows[1], "\033[1mxx\033[0m  \033[31m1\033[0m")

    def test_no_color_is_respected(self) -> None:
        """The NO_COLOR variable turns the colours off even on a terminal."""
        out = io.StringIO()
        out.isatty = lambda: True
        with mock.patch.dict(os.environ, {"NO_COLOR": "1"}):
            main(["wer", "a", "b"], out)
        self.assertNotIn("\033", out.getvalue())


class Demo(unittest.TestCase):
    def test_the_demo_passes_without_models_and_recordings(self) -> None:
        """Three scenes need nothing from data/; the other two are skipped and say how to fetch it."""
        out = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(data, "ROOT", Path(folder)),
        ):
            status = play(out, Style(False))
        self.assertEqual(status, 0, out.getvalue())
        self.assertIn("All 3 scenes that ran passed; 2 skipped.", out.getvalue())
        self.assertIn("uv run tools/fetch_dataset.py", out.getvalue())


if __name__ == "__main__":
    unittest.main()
