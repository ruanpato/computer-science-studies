"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from algorithm_analysis.cli import main
from algorithm_analysis.formatting import Style

WORK = Path(__file__).resolve().parent.parent
CHARTS = ("sorts", "quick-sort", "binary-search", "time-fit", "dynamic-array")


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Terminal(unittest.TestCase):
    def test_compare(self) -> None:
        """Each prediction is in a line, with what was measured next to it, and every one holds."""
        status, text = run("compare")
        self.assertEqual(status, 0, msg=text)
        self.assertEqual(text.count("  ok\n"), 16)
        self.assertRegex(text, r"merge sorted .* 10,485,760 +10,485,760 +0\.00%  ok")

    def test_compare_fails_with_a_wrong_count(self) -> None:
        """One comparison more in the file is enough for the exit status 1 and a line that says where."""
        recorded = WORK.parent / "data-structures" / "sorting-bench/measurements.csv"
        text = recorded.read_text(encoding="utf-8")
        self.assertIn("merge,sorted,1048576,10485760,", text)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "wrong.csv"
            wrong = text.replace(
                "merge,sorted,1048576,10485760,", "merge,sorted,1048576,10485761,"
            )
            path.write_text(wrong, encoding="utf-8")
            status, printed = run("compare", "--csv", str(path))
        self.assertEqual(status, 1)
        self.assertEqual(printed.count("FAILED"), 1)
        self.assertRegex(printed, r"merge sorted .* FAILED")

    def test_fit(self) -> None:
        """The binary insertion sort fits n lg n in the comparisons and n^2 in the time."""
        for metric, growth in (("comparisons", "n lg n"), ("time", "n^2")):
            status, text = run("fit", "--metric", metric)
            self.assertEqual(status, 0)
            self.assertRegex(
                text, rf"(?m)^binary-insertion random +{growth.replace('^', r'\^')}  "
            )

    def test_master(self) -> None:
        """A case of the theorem, and a recurrence that it does not solve."""
        status, text = run("master", "3", "2", "1")
        self.assertEqual(status, 0)
        self.assertIn("Case 1 of the master theorem: Theta(n^1.585).", text)
        _, text = run("master", "2", "2", "1", "1")
        self.assertIn("The master theorem does not apply.", text)
        self.assertIn("Theta(n lg^2 n)", text)

    def test_array(self) -> None:
        """Doubling gives 96 writes for 33 appends, and three places at a time give more."""
        status, text = run("array", "33")
        self.assertEqual(status, 0)
        self.assertRegex(text, r"(?m)^ +33 +33 +64 +96 +2\.909 ")
        _, text = run("array", "33", "--step", "3")
        self.assertRegex(text, r"(?m)^ +33 +1 +33 +198 +6\.000 ")

    def test_charts(self) -> None:
        """One command draws the five charts from the CSV file, and each file is a picture with lines in it."""
        with tempfile.TemporaryDirectory() as folder:
            status, text = run("plot", "--folder", folder)
            self.assertEqual(status, 0)
            self.assertEqual(text.count("wrote "), len(CHARTS))
            for name in CHARTS:
                tree = ElementTree.parse(Path(folder) / f"{name}.svg")
                paths = tree.findall(".//{http://www.w3.org/2000/svg}path")
                self.assertGreater(len(paths), 20)

    def test_charts_of_a_short_run(self) -> None:
        """A file with one sort only is refused with what is missing, and not with a trace."""
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "short.csv"
            path.write_text(
                "algorithm,input,size,comparisons,median_us\nheap,random,256,9,1\n",
                encoding="utf-8",
            )
            status, text = run("plot", "--csv", str(path), "--folder", folder)
            self.assertEqual(status, 2)
            self.assertIn("has no merge random.", text)
            status, text = run("figures", "--csv", str(path))
            self.assertEqual(status, 2)
            self.assertIn("has no merge random.", text)

    def test_refused(self) -> None:
        """What cannot be computed exits with 2 and says what to change."""
        for argv, message in (
            (("compare", "--csv", "no-such.csv"), "--csv"),
            (("master", "0", "2", "1"), "a >= 1"),
            (("array", "0"), "1 or more"),
            (("array", "9", "--factor", "1"), "more than 1"),
            (("array", "9", "--step", "0"), "1 or more"),
        ):
            status, text = run(*argv)
            self.assertEqual(status, 2, argv)
            self.assertIn(message, text)

    def test_demo(self) -> None:
        """The scripted session plays to the end without input, and checks itself."""
        status, text = run("demo")
        self.assertEqual(status, 0, msg=text)
        self.assertIn("All 7 scenes checked.", text)

    def test_colours(self) -> None:
        self.assertEqual(Style(False).bold("a"), "a")
        self.assertEqual(Style(True).bold("a"), "\033[1ma\033[0m")

    def test_without_a_command(self) -> None:
        """`python -m algorithm_analysis` compares, fits and draws, with no colours in a file."""
        with tempfile.TemporaryDirectory() as folder:
            done = subprocess.run(
                [sys.executable, "-m", "algorithm_analysis"],
                cwd=folder,
                env={**os.environ, "PYTHONPATH": str(WORK)},
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=False,
            )
            self.assertEqual(done.returncode, 0, msg=done.stderr)
            drawn = sorted(path.stem for path in Path(folder).glob("build/plots/*.svg"))
        self.assertEqual(drawn, sorted(CHARTS))
        self.assertIn("sort and input", done.stdout)
        self.assertNotIn("\033", done.stdout)


if __name__ == "__main__":
    unittest.main()
