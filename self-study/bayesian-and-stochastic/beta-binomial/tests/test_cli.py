"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from beta_binomial.cli import main

EXPECTED = Path(__file__).resolve().parent / "expected"


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


class Terminal(unittest.TestCase):
    def test_update_prints_the_report_of_tests_expected(self) -> None:
        """Sir Pounce's 13 broken mugs in 20 walks update a Beta(4, 6) prior into a Beta(17, 13)."""
        status, text = run(
            "update",
            "--prior",
            "4",
            "6",
            "--successes",
            "13",
            "--trials",
            "20",
            "--future",
            "5",
        )
        self.assertEqual(status, 0)
        self.assertEqual(
            text, (EXPECTED / "update-sir-pounce.txt").read_text(encoding="utf-8")
        )

    def test_coverage_with_a_seed_prints_the_same_table_every_time(self) -> None:
        """The coverage table for n = 10 and seed 2026 is the one in tests/expected/coverage-n10.txt."""
        status, text = run("coverage", "--trials", "10", "--seed", "2026")
        self.assertEqual(status, 0)
        self.assertEqual(
            text, (EXPECTED / "coverage-n10.txt").read_text(encoding="utf-8")
        )

    def test_wrong_values_are_refused_with_what_to_type(self) -> None:
        """Successes above the trials, a non-positive prior and a level of 95 each exit with 2 and a hint."""
        cases = [
            (
                ["update", "-x", "6", "-n", "5"],
                "--successes must be from 0 to --trials (5), not 6.",
            ),
            (
                ["update", "--prior", "0", "1", "-x", "1", "-n", "5"],
                "--prior needs two positive numbers",
            ),
            (
                ["update", "-x", "1", "-n", "5", "--level", "95"],
                "--level must be between 0 and 1",
            ),
            (
                ["coverage", "--draws", "0"],
                "--trials, --draws and --points must be at least 1",
            ),
        ]
        for argv, message in cases:
            status, text = run(*argv)
            self.assertEqual(status, 2, argv)
            self.assertIn(message, text)

    def test_the_demo_plays_every_scene_and_passes(self) -> None:
        """The demo plays its five scenes and checks each against a closed form."""
        status, text = run("demo")
        self.assertEqual(status, 0)
        self.assertEqual(text.count("checked:"), 5)
        self.assertTrue(text.rstrip().endswith("All 5 scenes passed."))

    def test_everything_the_program_prints_is_ascii(self) -> None:
        """The reports and the demo print only ASCII, which a Windows console in cp1252 can show."""
        for argv in (
            ["demo"],
            ["update", "-x", "0", "-n", "5", "--future", "3"],
            ["coverage"],
        ):
            _, text = run(*argv)
            self.assertTrue(text.isascii(), argv)

    def test_plot_writes_three_svg_charts(self) -> None:
        """plot writes the three charts as SVG files that parse as XML."""
        with tempfile.TemporaryDirectory() as folder:
            status, text = run(
                "plot", "-x", "13", "-n", "20", "--prior", "4", "6", "--out", folder
            )
            self.assertEqual(status, 0)
            names = sorted(path.name for path in Path(folder).iterdir())
            self.assertEqual(
                names,
                ["coverage.svg", "intervals.svg", "prior-likelihood-posterior.svg"],
            )
            for name in names:
                root = ElementTree.parse(Path(folder) / name).getroot()
                self.assertTrue(root.tag.endswith("svg"))
            self.assertEqual(text.count("wrote "), 3)


if __name__ == "__main__":
    unittest.main()
