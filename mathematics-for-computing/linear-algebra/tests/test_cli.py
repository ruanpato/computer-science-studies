"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from linear_algebra.cli import main

WORK = Path(__file__).resolve().parent.parent
EXPECTED = WORK / "tests" / "expected"
EXAMPLES = WORK / "examples"


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


def example(name: str) -> str:
    return str(EXAMPLES / name)


class Terminal(unittest.TestCase):
    def assert_expected(self, name: str, *argv: str) -> None:
        status, text = run(*argv)
        self.assertEqual(status, 0, msg=text)
        want = (EXPECTED / name).read_text(encoding="utf-8")
        self.assertEqual(text.replace(str(WORK), "<work>"), want)

    def test_solve_prints_each_stage_of_the_elimination(self) -> None:
        """The potion shop needs two row swaps and gives 4, 5 and 2 potions, as tests/expected says."""
        self.assert_expected(
            "solve-potion-shop.txt", "solve", example("potion-shop.txt"), "--steps"
        )

    def test_lu_prints_the_factors_the_determinant_and_the_inverse(self) -> None:
        """The goblin vault key factors with two swaps, and its determinant is -236."""
        self.assert_expected("lu-goblin-vault.txt", "lu", example("goblin-vault.txt"))

    def test_fit_prints_the_line_of_the_snail(self) -> None:
        """Sir Slimesalot runs about 3.12 cm per minute, by the normal equations, by QR and by NumPy."""
        self.assert_expected("fit-snail-race.txt", "fit", example("snail-race.txt"))

    def test_eigen_prints_the_long_run_of_the_gossip(self) -> None:
        """The power method finds the eigenvalue 1 of the cats' gossip matrix, with the first iterations."""
        self.assert_expected("eigen-cat-gossip.txt", "eigen", example("cat-gossip.txt"))

    def test_eigen_with_a_count_prints_the_principal_components(self) -> None:
        """Deflation gives the three eigenpairs of the dragon covariance, each checked against eigh."""
        self.assert_expected(
            "eigen-dragon-measurements.txt",
            "eigen",
            example("dragon-measurements.txt"),
            "--count",
            "3",
        )

    def test_solve_warns_about_a_badly_conditioned_system(self) -> None:
        """The wobbly bridge has kappa_1 = 40004, so solve says that 4.6 digits are at risk."""
        status, text = run("solve", example("wobbly-bridge.txt"), "--method", "lu")
        self.assertEqual(status, 0)
        self.assertIn("Solution by LU", text)
        self.assertIn("kappa_1(A) = 40004.0: up to about 4.6 of the 16", text)

    def test_solve_without_pivoting_stops_at_the_zero_pivot(self) -> None:
        """Without row swaps the potion shop meets a 0 pivot and says why, with exit status 1."""
        status, text = run("solve", example("potion-shop.txt"), "--no-pivoting")
        self.assertEqual(status, 1)
        self.assertIn("column 1 has no nonzero pivot", text)

    def test_conditioning_prints_the_hilbert_table_and_lauchli(self) -> None:
        """The Hilbert table has one row per n, and the normal equations fail for the Lauchli matrix."""
        status, text = run("conditioning", "--max-size", "8")
        self.assertEqual(status, 0)
        rows = [line for line in text.splitlines() if line[:3].strip().isdigit()]
        self.assertEqual([int(line[:3]) for line in rows], list(range(2, 9)))
        self.assertIn("normal equations: failed", text)
        self.assertIn("QR:               x = (1.000000000, 1.000000000)", text)

    def test_compare_passes_and_lists_every_routine(self) -> None:
        """compare prints one row per routine and exits with 0 when every difference is below 1e-9."""
        status, text = run("compare", "--sizes", "2", "6", "--trials", "2")
        self.assertEqual(status, 0)
        self.assertIn("Every difference is below 1e-09.", text)
        self.assertIn("symmetric_eigenpairs", text)

    def test_timing_prints_a_row_per_size(self) -> None:
        """timing measures the three solvers for each size asked for."""
        status, text = run("timing", "--sizes", "4", "8", "--repeat", "1")
        self.assertEqual(status, 0)
        self.assertEqual(
            sum(line.split()[:1] in (["4"], ["8"]) for line in text.splitlines()), 2
        )

    def test_the_charts_are_svg_files(self) -> None:
        """conditioning --plot and timing --plot write SVG charts that parse as XML."""
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(
                run("conditioning", "--max-size", "6", "--plot", folder)[0], 0
            )
            self.assertEqual(
                run("timing", "--sizes", "4", "--repeat", "1", "--plot", folder)[0], 0
            )
            for name in ("conditioning.svg", "timing.svg"):
                root = ElementTree.parse(Path(folder) / name).getroot()
                self.assertTrue(root.tag.endswith("svg"))

    def test_wrong_input_is_refused_with_what_to_do(self) -> None:
        """A missing file, a file without b, a bad degree or size each exit with a message and a hint."""
        cases = [
            (
                ["solve", "no-such-file.txt"],
                2,
                "The examples are in the examples/ folder",
            ),
            (
                ["solve", example("goblin-vault.txt")],
                1,
                "end each row of the file with '| b_i'",
            ),
            (["fit", example("goblin-vault.txt")], 1, "two columns, t and y"),
            (
                ["fit", example("snail-race.txt"), "--degree", "-1"],
                2,
                "--degree must be 0 or more",
            ),
            (
                ["fit", example("snail-race.txt"), "--degree", "11"],
                1,
                "at least 12 points",
            ),
            (["eigen", example("cat-gossip.txt"), "--count", "2"], 1, "symmetric"),
            (
                ["conditioning", "--max-size", "40"],
                2,
                "--max-size must be from 2 to 14",
            ),
            (["compare", "--trials", "0"], 2, "--trials must be at least 1"),
        ]
        for argv, code, message in cases:
            status, text = run(*argv)
            self.assertEqual(status, code, msg=argv)
            self.assertIn(message, text, msg=argv)

    def test_the_demo_plays_every_scene_and_checks_it(self) -> None:
        """The demo plays nine scenes without input and ends with every check passed."""
        status, text = run("demo")
        self.assertEqual(status, 0, msg=text)
        self.assertEqual(text.count("   checked: "), 10)
        self.assertNotIn("FAILED", text)
        self.assertTrue(text.rstrip().endswith("All 9 scenes checked."))

    def test_output_is_ascii_and_has_no_colour_codes(self) -> None:
        """With --no-color nothing but plain ASCII reaches the terminal."""
        _, text = run("demo")
        self.assertTrue(text.isascii())
        self.assertNotIn("\033[", text)

    def test_python_dash_m_runs_and_honours_no_color(self) -> None:
        """python -m linear_algebra runs as a program, and NO_COLOR alone turns the colours off."""
        result = subprocess.run(
            [sys.executable, "-m", "linear_algebra", "lu", example("goblin-vault.txt")],
            cwd=WORK,
            env={**os.environ, "NO_COLOR": "1"},
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn(
            "det A = (-1)^2 * (product of the diagonal of U) = -236.000000",
            result.stdout,
        )
        self.assertNotIn("\033[", result.stdout)


if __name__ == "__main__":
    unittest.main()
