"""The terminal interface from end to end, on the hand-written passengers and the invented voyage."""

import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from titanic import cli
from titanic.data import WORK

SYNTHETIC = ["--synthetic", "--train-size", "240", "--test-size", "60"]
QUICK = ["--repeats", "1", "--folds", "3"]


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(err):
        status = cli.main(["--no-color", *argv], out)
    return status, out.getvalue(), err.getvalue()


class CommandsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_describe_counts_survivors_and_empty_fields(self):
        status, text, _ = run("describe", "--sample")
        self.assertEqual(status, 0)
        self.assertIn("16 passengers, 9 survived (56.2%)", text)
        self.assertIn("Survival by deck of the first cabin", text)

    def test_plots_are_svg_files(self):
        status, _, _ = run("plots", *SYNTHETIC, "--out", str(self.folder))
        self.assertEqual(status, 0)
        charts = sorted(self.folder.glob("*.svg"))
        self.assertEqual(len(charts), 9)
        for chart in charts:
            self.assertTrue(ET.parse(chart).getroot().tag.endswith("svg"), chart.name)

    def test_features_show_what_fit_learned(self):
        status, text, _ = run("features", "--features", "basic")
        self.assertEqual(status, 0)
        self.assertIn("median age by title Master 4, Miss 21.5", text)
        self.assertIn("Wobblebottom", text)

    def test_compare_puts_the_best_model_first(self):
        status, text, _ = run(
            "compare", *SYNTHETIC, *QUICK, "--models", "majority", "logistic"
        )
        self.assertEqual(status, 0)
        rows = [
            line.split()[0]
            for line in text.splitlines()
            if line.startswith(("majority", "logistic"))
        ]
        self.assertEqual(rows, ["logistic", "majority"])

    def test_ablation_tune_curve_and_explain_run(self):
        commands = [
            ("ablation", "--model", "logistic", *QUICK),
            ("tune", "--model", "logistic", "--budget", "2", "--folds", "3"),
            (
                "curve",
                "--model",
                "logistic",
                "--folds",
                "3",
                "--out",
                str(self.folder / "curve.svg"),
            ),
            ("explain", "--model", "logistic", "--folds", "3", "--shuffles", "2"),
        ]
        expected = [
            "without title",
            "nested estimate",
            "training rows",
            "Accuracy by sex and class",
        ]
        for argv, fragment in zip(commands, expected, strict=True):
            status, text, err = run(argv[0], *SYNTHETIC, *argv[1:])
            self.assertEqual(status, 0, err)
            self.assertIn(fragment, text)

    def test_predict_writes_a_valid_file_and_validate_agrees(self):
        path = self.folder / "submission.csv"
        status, text, _ = run(
            "predict", *SYNTHETIC, *QUICK, "--model", "logistic", "--out", str(path)
        )
        self.assertEqual(status, 0)
        self.assertIn("format    valid", text)
        status, text, _ = run("validate", *SYNTHETIC, str(path))
        self.assertEqual((status, "valid for the 60 passengers" in text), (0, True))

    def test_validate_rejects_a_broken_file(self):
        path = self.folder / "broken.csv"
        path.write_text("PassengerId,Survived\n241,3\n", encoding="utf-8")
        status, text, _ = run("validate", *SYNTHETIC, str(path))
        self.assertEqual(status, 1)
        self.assertIn("Survived is '3'", text)

    def test_the_log_counts_what_fits_today(self):
        path = self.folder / "log.md"
        path.write_text(
            "| # | Date | Model | Commit subject | Submission SHA-256 | CV accuracy | Public score |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| 1 | 2026-12-01 | logistic | feat: add it | `{'b' * 64}` | 0.75 | 0.5 |\n",
            encoding="utf-8",
        )
        status, text, _ = run("log", "--file", str(path), "--today", "2026-12-01")
        self.assertEqual(status, 0)
        self.assertIn(
            "logged on 2026-12-01: 1; the rules allow 10 a day, so 9 more fit", text
        )

    def test_missing_competition_files_say_how_to_fetch_them(self):
        status, _, err = run("describe", "--data", str(self.folder / "nowhere.zip"))
        self.assertEqual(status, 2)
        self.assertIn("fetch.py", err)
        self.assertIn("--synthetic", err)

    def test_an_unknown_model_is_an_error_of_the_command_line(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cli.main(["predict", "--model", "oracle"])

    def test_python_dash_m_titanic_shows_the_commands(self):
        result = subprocess.run(
            [sys.executable, "-m", "titanic", "--help"],
            cwd=WORK,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0)
        for command in (
            "describe",
            "compare",
            "predict",
            "validate",
            "notebook",
            "demo",
        ):
            self.assertIn(command, result.stdout)


class DemoTest(unittest.TestCase):
    def test_the_demo_runs_without_input_and_every_one_of_its_checks_passes(self):
        status, text, _ = run("demo")
        self.assertEqual(status, 0, text[-2000:])
        self.assertIn("All 7 scenes passed.", text)
        self.assertNotIn("FAILED", text)


if __name__ == "__main__":
    unittest.main()
