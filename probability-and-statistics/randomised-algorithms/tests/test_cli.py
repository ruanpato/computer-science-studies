"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from randomised import cli
from randomised.cli import main

EXPECTED = Path(__file__).resolve().parent / "expected"


def run(*argv: str, typed: str = "") -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out, io.StringIO(typed))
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

    def test_quicksort(self) -> None:
        """The mean of 200 sorts of each size, the inputs that ruin the first pivot, and the whole law for 30 items."""
        self.assert_prints("sort.txt", "sort")
        self.assert_prints("spread.txt", "spread")

    def test_primes(self) -> None:
        """Four numbers with the reason of each answer, and the composites that deceive the test."""
        self.assert_prints("prime.txt", "prime")
        self.assert_prints("liars.txt", "liars")

    def test_keys(self) -> None:
        """Five keys as a table, and as the input of security/rsa."""
        self.assert_prints("rsa.txt", "rsa")
        status, text = run("rsa", "--lines", "--keys", "2")
        self.assertEqual(status, 0)
        n, e, c = map(int, text.splitlines()[0].split())
        self.assertEqual((n, e, c), (1_308_309_473, 65_537, 88_686_178))

    def test_bloom(self) -> None:
        """The false positives of seven filters, and a filter of 32 bits that can be followed by hand."""
        self.assert_prints("bloom.txt", "bloom")
        self.assert_prints("bits.txt", "bits")

    def test_reservoir(self) -> None:
        """Every place of the queue wins as often as the others, and what the two algorithms cost."""
        self.assert_prints("reservoir.txt", "reservoir")

    def test_the_times(self) -> None:
        """The race counts the same operations in every run. Its times are not compared with anything."""
        status, text = run("race", "--digits", "4", "6")
        self.assertEqual(status, 0)
        rows = [line.split()[:3] for line in text.splitlines()[2:]]
        self.assertEqual(rows, [["6,577", "41", "295"], ["803,053", "448", "490"]])

    def test_every_other_command(self) -> None:
        """The commands with no saved output run, and say what they should."""
        cases = [
            (("bloom", "--scheme", "raw"), "Outside: 2, k = 1, "),
            (("hashing", "--filters", "5"), "1,000, 12"),
            (("prime", "2", "9", "1"), "9 is composite"),
            (("prime", "2", "9", "1"), "1 is not prime: no round is needed."),
            (("prime", str(2**89 - 1), "--rounds", "5"), "9.8e-04 at most"),
            (("mermaid",), "xychart-beta"),
            (("reservoir", "--items", "3", "--size", "3", "--runs", "9"), "100"),
            (("spread", "--size", "3", "--runs", "900"), "900 sorts of 3 items"),
        ]
        for argv, text in cases:
            status, printed = run(*argv)
            self.assertEqual(status, 0, argv)
            self.assertIn(text, printed)

    def test_pick(self) -> None:
        """Three lines of the standard input, the same ones for the same seed, and all of them when there are few."""
        lines = "".join(f"line {k}\n" for k in range(50))
        first = run("pick", "3", "--seed", "1", typed=lines)
        self.assertEqual(first, run("pick", "3", "--seed", "1", typed=lines))
        self.assertEqual(len(set(first[1].splitlines()) & set(lines.splitlines())), 3)
        self.assertEqual(run("pick", "3", typed="one\ntwo"), (0, "one\ntwo\n"))

    def test_wrong_values_are_refused_with_what_to_type(self) -> None:
        """Impossible numbers each exit with 2 and say what is possible."""
        cases = [
            (["sort", "--sizes", "2"], "--sizes takes numbers from 3 to 5,000, not 2."),
            (["sort", "--runs", "0"], "--runs goes from 1 to 1,000,000, not 0."),
            (["spread", "--size", "101"], "--size goes from 3 to 100, not 101."),
            (["liars", "7"], "liars are for odd composites, and 7 is not one."),
            (["liars", "10"], "and 10 is not one."),
            (["bloom", "--bits-per-item", "0"], "--bits-per-item takes numbers from 1"),
            (["reservoir", "--size", "21"], "from its size to 100."),
            (["race", "--digits", "30"], "from 2 to 14, not 30."),
            (["pick", "0"], "from 1 to 1,000,000, not 0."),
        ]
        for argv, text in cases:
            status, printed = run(*argv)
            self.assertEqual(status, 2, argv)
            self.assertIn(text, printed)

    def test_a_missing_library(self) -> None:
        """Without matplotlib the command plot says what to install, and exits with 3."""
        with mock.patch.dict("sys.modules", matplotlib=None):
            status, text = run("plot")
        self.assertEqual(status, 3)
        self.assertIn("pip install matplotlib", text)

    def test_colours(self) -> None:
        """A terminal gets colours; --no-color and NO_COLOR turn them off, and a file gets none."""

        def painted(*argv: str, **variables: str) -> bool:
            out = Screen()
            with mock.patch.dict("os.environ", variables):
                main([*argv, "bits"], out)
            return "\033[" in out.getvalue()

        with mock.patch.dict("os.environ"):
            cli.os.environ.pop("NO_COLOR", None)
            self.assertTrue(painted())
            self.assertFalse(painted("--no-color"))
            self.assertFalse(painted(NO_COLOR="1"))
            out = io.StringIO()
            main(["bits"], out)
            self.assertNotIn("\033[", out.getvalue())

    def test_the_demo(self) -> None:
        """Eight scenes play without input, and each one checks what it says."""
        status, text = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked: "), 8)
        self.assertTrue(text.endswith("All 8 scenes passed.\n"))

    def test_the_demo_stops_at_a_failure(self) -> None:
        """A scene whose check fails ends the demo with exit status 1."""
        with mock.patch("randomised.quicksort.worst_comparisons", return_value=0):
            status, text = run("demo")
        self.assertEqual(status, 1)
        self.assertIn("FAILED: ", text)
        self.assertNotIn("Scene 2", text)

    def test_the_charts(self) -> None:
        """Five SVG files that are valid XML, with the same bytes in every run."""
        with tempfile.TemporaryDirectory() as folder:
            files = []
            for name in ("a", "b"):
                status, text = run("plot", "--out", f"{folder}/{name}")
                self.assertEqual(status, 0)
                self.assertEqual(text.count("wrote "), 5)
                files.append(
                    [p.read_bytes() for p in sorted(Path(folder, name).iterdir())]
                )
        self.assertEqual(files[0], files[1])
        for content in files[0]:
            self.assertTrue(ElementTree.fromstring(content).tag.endswith("svg"))


if __name__ == "__main__":
    unittest.main()
