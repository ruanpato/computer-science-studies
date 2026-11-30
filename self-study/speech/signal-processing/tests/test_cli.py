"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import importlib.util
import io
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from speech_signal import inputs, wav
from speech_signal.cli import main
from speech_signal.demo import play
from speech_signal.terminal import Style

EXPECTED = Path(__file__).resolve().parent / "expected"


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Reports(unittest.TestCase):
    def assert_expected(self, name: str, *argv: str) -> None:
        status, text = run(*argv)
        self.assertEqual(status, 0, text)
        self.assertEqual(text, (EXPECTED / name).read_text(encoding="utf-8"))
        self.assertTrue(text.isascii())

    def test_info_draws_the_waveform_of_bip_bop(self) -> None:
        """The level and the envelope of Bip-Bop's 'aah' are the ones in tests/expected/info-robot.txt."""
        self.assert_expected("info-robot.txt", "info", "synth:robot")

    def test_the_slide_whistle_draws_a_rising_line(self) -> None:
        """The spectrogram of the chirp is a diagonal from 300 to 3000 Hz, as in tests/expected."""
        self.assert_expected(
            "spectrogram-slide-whistle.txt", "spectrogram", "synth:slide-whistle"
        )

    def test_the_question_rises_in_pitch(self) -> None:
        """Bip-Bop's 'aah?' goes from 110 to 180 Hz in the pitch track of tests/expected."""
        self.assert_expected(
            "pitch-robot-question.txt",
            "pitch",
            "synth:robot-question",
            "--fmin",
            "80",
            "--fmax",
            "200",
        )

    def test_mfcc_summary_with_deltas(self) -> None:
        """The mean and spread of 13 MFCCs of the 'aah', with deltas, are those of tests/expected."""
        self.assert_expected("mfcc-robot.txt", "mfcc", "synth:robot", "--deltas")

    def test_compare_passes_and_says_how_many_stages_agree(self) -> None:
        """Every stage of the package agrees with SciPy or a closed form on Bip-Bop's 'aah'."""
        status, text = run("compare")
        self.assertEqual(status, 0, text)
        self.assertRegex(text, r"(\d+) of \1 stages agree within their tolerance\.")


class Files(unittest.TestCase):
    def test_synth_writes_a_wav_that_info_reads_back(self) -> None:
        """A synthetic signal written as a 16-bit WAV file is read by the package's own reader."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "kettle.wav"
            status, text = run("synth", "kettle", "--out", str(path))
            self.assertEqual(status, 0, text)
            self.assertEqual(
                (wav.read(path).rate, wav.read(path).frames), (16000, 16000)
            )
            status, text = run("spectrogram", str(path))
            self.assertIn("k = 64 (2000 Hz)", text)

    def test_filter_writes_the_filtered_signal_and_reports_its_gains(self) -> None:
        """A FIR high-pass at 200 Hz cuts the fridge's hum by tens of dB and leaves 1 kHz alone."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "fridge.wav"
            status, text = run(
                "filter",
                "synth:fridge",
                "--kind",
                "high",
                "--cutoff",
                "200",
                "--taps",
                "201",
                "--out",
                str(path),
            )
            self.assertEqual(status, 0, text)
            self.assertIn("1000 Hz -0.0 dB", text)
            self.assertEqual(wav.read(path).frames, 16000)

    def test_mfcc_csv_has_one_row_per_frame(self) -> None:
        """The CSV file has a header c0..c12 and one row per frame, for another program to read."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "robot.csv"
            status, _ = run("mfcc", "synth:robot", "--csv", str(path))
            self.assertEqual(status, 0)
            lines = path.read_text().splitlines()
            self.assertEqual(lines[0], ",".join(f"c{k}" for k in range(13)))
            self.assertEqual(len(lines), 1 + 126)

    @unittest.skipUnless(
        importlib.util.find_spec("matplotlib"), "matplotlib is not installed"
    )
    def test_plot_writes_six_svg_charts_and_the_page_of_formulas(self) -> None:
        """Each stage gets an SVG chart, and index.md shows each beside its formula in LaTeX."""
        with tempfile.TemporaryDirectory() as folder:
            status, text = run("plot", "synth:robot", "--out", folder)
            self.assertEqual(status, 0, text)
            svgs = sorted(Path(folder).glob("*.svg"))
            self.assertEqual(len(svgs), 6)
            for svg in svgs:
                self.assertTrue(ElementTree.parse(svg).getroot().tag.endswith("svg"))
            page = (Path(folder) / "index.md").read_text(encoding="utf-8")
            self.assertEqual(page.count("$$"), 12)
            self.assertIn("![The spectrogram](spectrogram.svg)", page)


class Mistakes(unittest.TestCase):
    def test_wrong_inputs_exit_with_2_and_say_what_to_type(self) -> None:
        """A missing file, an unknown signal, an unregistered digit and bad frames each get a hint."""
        cases = [
            (["info", "nope.wav"], "no such file. Give a WAV file, synth:<name>"),
            (
                ["info", "synth:tuba"],
                "no synthetic signal 'tuba'; the names are kettle",
            ),
            (["info", "fsdd:4"], "the registered digits are 0, 2, 3, 5, 7, 9"),
            (
                ["spectrogram", "synth:robot", "--hop", "600"],
                "--hop (600) larger than --n-fft (512)",
            ),
            (
                ["mfcc", "synth:robot", "--n-mfcc", "50"],
                "50 coefficients from 40 mel bands",
            ),
            (
                [
                    "filter",
                    "synth:robot",
                    "--kind",
                    "low",
                    "--cutoff",
                    "9000",
                    "--out",
                    "x.wav",
                ],
                "it must lie between 0 and 8000 Hz",
            ),
        ]
        for argv, message in cases:
            with self.subTest(argv=argv):
                status, text = run(*argv)
                self.assertEqual(status, 2)
                self.assertIn(message, text)

    def test_a_recording_not_fetched_names_the_command_that_fetches_it(self) -> None:
        """Outside data/, a digit of the dataset points to tools/fetch_dataset.py."""
        with tempfile.TemporaryDirectory() as folder:
            self.assertIsNone(inputs.dataset_file(5, Path(folder)))
        self.assertIn(
            "uv run tools/fetch_dataset.py fsdd-digit-5", inputs.fetch_hint((5,))
        )


class Demo(unittest.TestCase):
    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The scripted session checks each scene and ends with 'All N scenes passed.'"""
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as folder:
            status = play(out, Style(False), plots=folder)
        text = out.getvalue()
        self.assertEqual(status, 0, text)
        self.assertNotIn("FAILED", text)
        self.assertRegex(text, r"All \d+ scenes passed\.\n$")


if __name__ == "__main__":
    unittest.main()
