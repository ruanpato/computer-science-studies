"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import json
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock
from xml.etree import ElementTree

from montecarlo.cli import main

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

    def test_draw(self) -> None:
        """20,000 Poisson numbers beside their probabilities, with the mean, the variance and the largest gap."""
        self.assert_prints("draw-poisson.txt", "draw")

    def test_limit(self) -> None:
        """The means of 1, 2, 5, 30 and 200 exponential waits, one strip for each, becoming the normal one."""
        self.assert_prints("limit-exponential.txt", "limit")

    def test_estimate(self) -> None:
        """What is left of a pastel, with the crumbs drawn on the tray."""
        self.assert_prints("estimate-pastel.txt", "estimate", "pastel")

    def test_intervals(self) -> None:
        """The coverage of the intervals for a mean and for a proportion, and thirty intervals drawn."""
        self.assert_prints("mean-normal.txt", "mean")
        self.assert_prints("proportion.txt", "proportion")
        self.assert_prints("fan.txt", "fan")

    def test_tests(self) -> None:
        """Ten pasteis against a claim, the two errors of the tests, and ten looks at the same data."""
        self.assert_prints("sample.txt", "sample", "--sigma", "5")
        self.assert_prints("errors-normal.txt", "errors")
        self.assert_prints("power.txt", "power")
        self.assert_prints("peek.txt", "peek")

    def test_every_other_command(self) -> None:
        """The commands with no saved output run, and say what they should."""
        small = ("--repeats", "500")
        cases = [
            (("draw", "normal", "--mean", "0", "--sd", "1"), "normal with mean 0 and"),
            (("draw", "poisson", "--mean", "400"), "All within 4.5 standard errors."),
            (("draw", "exponential", "--rate", "3"), "exponential with rate 3"),
            (("limit", "cauchy", *small), "without a variance there is no theorem"),
            (("limit", "raffle", "--sizes", "7", *small), "normal |...."),
            (("estimate", "pi", "--counts", "50", "200"), "3.141593"),
            (("race", "--points", "10", "--runs", "100"), "stratified"),
            (("mean", "exponential", "--sizes", "4", *small), "n = 4"),
            (("proportion", "--sizes", "9", "--p", "0.3", *small), "n = 9, p = 0.3"),
            (("bootstrap", "--sizes", "5", "--copies", "100", *small), "bootstrap t"),
            (
                ("sample", "1", "2", "3", "--claim", "2", "--sides", "less"),
                "is below 2",
            ),
            (("p-values", *small), "500 p-values"),
        ]
        for argv, text in cases:
            status, printed = run(*argv)
            self.assertEqual(status, 0, argv)
            self.assertIn(text, printed)

    def test_wrong_values_are_refused_with_what_to_type(self) -> None:
        """Impossible numbers each exit with 2 and a hint."""
        cases = [
            (["draw", "poisson", "--mean", "0"], "at most 1,000,000, not 0."),
            (["draw", "normal", "--sd", "-1"], "must be above 0, not -1."),
            (["draw", "exponential", "--mean", "2"], "1 over its rate; use --rate."),
            (["draw", "--draws", "5"], "--draws must be between 100 and 5,000,000"),
            (["draw", "--seed", "-1"], "--seed must be between 0 and"),
            (
                ["limit", "--sizes", "0"],
                "--sizes must be between 1 and 100,000, not 0.",
            ),
            (["mean", "--sizes", "1"], "--sizes must be between 2 and 100,000, not 1."),
            (["mean", "--level", "95"], "the level must be between 0 and 1, not 95."),
            (
                ["mean", "--sizes", "100000", "--repeats", "900000"],
                "use fewer repeats.",
            ),
            (["proportion", "--p", "0.1"], "give both --sizes and --p, or neither."),
            (["proportion", "--sizes", "9", "--p", "1"], "between 0 and 1, not 1."),
            (["errors", "--alpha", "5"], "--alpha must be between 0 and 1, not 5."),
            (["estimate", "--counts", "0"], "--counts must be between 1 and"),
            (["race", "--points", "7"], "use an even number, not 7."),
            (["sample", "3"], "a sample of 2 or more."),
            (["sample", "3", "nan"], "has to be a finite number."),
            (["power", "--shifts", "1e-9"], "a sample that nobody can take."),
        ]
        for argv, message in cases:
            status, text = run(*argv)
            self.assertEqual(status, 2, argv)
            self.assertIn(message, text)

    def test_colours_need_a_terminal_and_obey_no_color(self) -> None:
        """On a terminal the headers are bold; with NO_COLOR the report is plain text."""
        for variable, coloured in (("", True), ("1", False)):
            out = Screen()
            with mock.patch.dict("os.environ", {"NO_COLOR": variable}):
                main(["sample"], out)
            self.assertEqual("\033[" in out.getvalue(), coloured)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its scenes, checks each one, and prints only ASCII."""
        status, text = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked:"), text.count("== Scene"))
        self.assertTrue(text.rstrip().endswith("All 10 scenes passed."))
        self.assertTrue(text.isascii())

    def test_the_interactive_page(self) -> None:
        """The page is one HTML file without links to anything, and its data have five sources with ten sizes each."""
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(run("page", "--out", folder)[0], 0)
            text = (Path(folder) / "limit.html").read_text(encoding="utf-8")
        parser, found = HTMLParser(), []
        parser.handle_starttag = lambda tag, attributes: found.append(
            (tag, dict(attributes))
        )
        parser.feed(text)
        self.assertFalse([one for _, one in found if "src" in one or "href" in one])
        self.assertNotIn("http", text.replace("http://www.w3.org/2000/svg", ""))
        line = text.partition("const sources = ")[2].partition(";\n")[0]
        sources = json.loads(line)
        self.assertEqual([len(one["steps"]) for one in sources], [10] * 5)
        for one in sources:
            for step in one["steps"]:
                bars = step["z"] or step["raw"]
                self.assertLess(sum(bars["heights"]) * bars["width"], 1.001)
        self.assertIsNone(sources[-1]["mean"])

    def test_plot_writes_five_svg_charts(self) -> None:
        """plot writes its charts as SVG files that parse as XML."""
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            self.skipTest("matplotlib is not installed; the container image has it")
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(run("plot", "--out", folder)[0], 0)
            names = sorted(path.stem for path in Path(folder).iterdir())
            charts = ["coverage", "distributions", "errors", "limit", "power"]
            self.assertEqual(names, charts)
            for name in names:
                root = ElementTree.parse(Path(folder) / f"{name}.svg").getroot()
                self.assertTrue(root.tag.endswith("svg"))


if __name__ == "__main__":
    unittest.main()
