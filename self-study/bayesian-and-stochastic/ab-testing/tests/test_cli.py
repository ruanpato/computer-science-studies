"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from abtest import demo
from abtest.cli import main

EXPECTED = Path(__file__).resolve().parent / "expected"


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Screen(io.StringIO):
    """An output that says it is a terminal."""

    def isatty(self) -> bool:
        return True


class Terminal(unittest.TestCase):
    def assert_prints(self, name: str, *argv: str) -> None:
        status, text = run(*argv)
        self.assertEqual(status, 0)
        self.assertEqual(text, (EXPECTED / name).read_text(encoding="utf-8"))

    def test_the_full_report(self) -> None:
        """The two signs of the ferry, with the intervals, the losses, the test and how to read each number."""
        self.assert_prints("report-ferry.txt", "report")

    def test_the_cases_and_the_priors(self) -> None:
        """Four questions with three rules, and the first one with five priors."""
        self.assert_prints("cases.txt", "cases")
        self.assert_prints("prior-ferry.txt", "prior")

    def test_a_case_and_its_counts_are_the_same(self) -> None:
        """`report choir` and `report 90/1000 54/1000` differ only in the question and the two texts."""
        named, typed = run("report", "choir")[1], run("report", "90/1000", "54/1000")[1]
        self.assertTrue(named.endswith(typed))
        self.assertIn("the geese", named)

    def test_every_other_command(self) -> None:
        """The commands with no saved output run, and say what they should."""
        quick = ("--runs", "2000")
        cases = [
            (("prob", "bell", "--draws", "1000"), "0.960109549893"),
            (("prob", "1/2", "2/3", "--prior", "0.5", "0.5"), "All within 4.5"),
            (("prior", "choir", "--prior", "2", "3"), "yours"),
            (("report", "0/5", "5/5"), "Beta(6, 1)"),
            (("report", "1/100000", "40/100000"), "<0.0001"),
            (
                ("size", "--sizes", "30", "--rates", "0.2", *quick),
                "rate 0.2, 30 people",
            ),
            (
                ("looks", "--looks", "3", "--step", "20", *quick),
                "3 looks, 60 people each",
            ),
            (("looks", "--looks", "1", *quick), "1 look, 50 people each"),
            (("worlds", "--looks", "4", *quick), "The prior is right, and wide"),
        ]
        for argv, text in cases:
            status, printed = run(*argv)
            self.assertEqual(status, 0, argv)
            self.assertIn(text, printed)
            self.assertTrue(printed.isascii(), argv)

    def test_wrong_values_are_refused_with_what_to_type(self) -> None:
        """Impossible counts, priors and plans each exit with 2 and a hint."""
        cases = [
            (["report", "24", "36"], "such as 24/200, not '24'."),
            (["report", "24/200"], "such as 24/200 36/200."),
            (["report", "goat"], "the cases are ferry, soup, bell, choir."),
            (["report", "5/3", "1/2"], "not 5/3."),
            (["report", "1/2", "1/2", "1/2"], "the counts of A and of B"),
            (["report", "1/2000000", "1/2"], "up to 1,000,000 people"),
            (["prior", "--prior", "0", "1"], "between 0.5 and 100,000, not 0."),
            (["report", "--draws", "1"], "--draws must be between 100 and 5,000,000"),
            (["looks", "--rate", "1"], "between 0.001 and 0.999, not 1."),
            (["looks", "--step", "500"], "use fewer looks or a smaller step."),
            (
                ["looks", "--runs", "200000", "--looks", "50", "--step", "5"],
                "fewer runs",
            ),
            (["cases", "--sure", "0.3"], "between 0.5 and 1 sure, not 0.3."),
            (["size", "--alpha", "2"], "alpha must be between 0 and 1, not 2."),
            (["worlds", "--care", "0"], "the loss has to be between 0 and 1"),
        ]
        for argv, text in cases:
            status, printed = run(*argv)
            self.assertEqual(status, 2, argv)
            self.assertIn(text, printed)
            self.assertEqual(printed.count("\n"), 1, printed)

    def test_colours(self) -> None:
        """On a terminal there are colours, unless --no-color or NO_COLOR says no."""
        with mock.patch.dict(os.environ):
            os.environ.pop("NO_COLOR", None)
            screen = Screen()
            main(["cases"], screen)
            self.assertIn("\033[", screen.getvalue())
            screen = Screen()
            main(["--no-color", "cases"], screen)
            self.assertNotIn("\033[", screen.getvalue())
            os.environ["NO_COLOR"] = "1"
            screen = Screen()
            main(["cases"], screen)
            self.assertNotIn("\033[", screen.getvalue())

    def test_the_charts(self) -> None:
        """Five SVG files are written, and each one is valid XML."""
        with tempfile.TemporaryDirectory() as folder:
            status, printed = run("plot", "--out", folder)
            self.assertEqual(status, 0)
            files = sorted(Path(folder).glob("*.svg"))
            self.assertEqual(printed.count("wrote "), 5)
            self.assertEqual(
                [one.stem for one in files],
                ["calibration", "difference", "looks", "posteriors", "priors"],
            )
            for one in files:
                self.assertTrue(ElementTree.parse(one).getroot().tag.endswith("svg"))

    def test_the_demonstration(self) -> None:
        """Eight scenes play without input, and each one is checked."""
        status, printed = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(printed.count("checked: "), 8)
        self.assertIn("All 8 scenes passed.", printed)

    def test_a_broken_scene_stops_the_demonstration(self) -> None:
        """When a check fails, the demonstration says so and exits with 1."""
        with mock.patch.object(demo.posterior, "by_sum", return_value=0.5):
            status, printed = run("demo")
        self.assertEqual(status, 1)
        self.assertIn("FAILED", printed)
        self.assertNotIn("Scene 3", printed)
