"""The terminal interface from end to end: each test says in its docstring what it demonstrates."""

import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from numerical_methods.cli import CHART_NAMES, main

WORK = Path(__file__).resolve().parent.parent
EXPECTED = WORK / "tests" / "expected"
DUCK = "x**3 - 3*x**2 + 1"


def run(*argv: str) -> tuple[int, str]:
    out = io.StringIO()
    status = main(["--no-color", *argv], out)
    return status, out.getvalue()


def example(name: str) -> str:
    return str(WORK / "examples" / name)


class Terminal(unittest.TestCase):
    def test_bisection_prints_the_midpoints(self) -> None:
        """The whole report of bisection on the duck is the one in tests/expected."""
        status, text = run("root", DUCK, "--bracket", "0", "1")
        self.assertEqual(status, 0, msg=text)
        want = (EXPECTED / "root-duck-bisection.txt").read_text(encoding="utf-8")
        self.assertEqual(text, want)

    def test_solve_prints_the_sweeps_of_the_soup(self) -> None:
        """The three cooks converge to (3, 2, 1) in 18 sweeps, as tests/expected says but for the last line, whose
        difference from LU is rounding."""
        status, text = run("solve", example("soup-swap.txt"))
        self.assertEqual(status, 0, msg=text)
        want = (EXPECTED / "solve-soup-swap.txt").read_text(encoding="utf-8")
        self.assertEqual(text.splitlines()[:-1], want.splitlines()[:-1])
        self.assertTrue(text.splitlines()[-1].startswith("18 sweeps; "))

    def test_newton_takes_the_derivative_of_the_formula_typed(self) -> None:
        """No derivative is asked for: cos x = x is solved from 1 alone."""
        status, text = run("root", "cos(x) - x", "--start", "1")
        self.assertEqual(status, 0)
        self.assertIn("root 0.73908513321516", text)

    def test_the_secant_method(self) -> None:
        """Two points and no derivative: the square root of 2 from 1 and 2."""
        status, text = run(
            "root", "x**2 - 2", "--method", "secant", "--start", "1", "2"
        )
        self.assertEqual(status, 0)
        self.assertIn("root 1.41421356237309", text)

    def test_the_goats_diverge_and_the_order_of_rows_is_suggested(self) -> None:
        """A system that diverges exits with 1, says which order of the rows converges and gives the answer of LU."""
        status, text = run("solve", example("stubborn-goats.txt"))
        self.assertEqual(status, 1)
        self.assertIn("Gauss-Seidel diverged", text)
        self.assertIn("rows in the order 2 1", text)
        self.assertIn("x = (2.000000 1.000000)", text)

    def test_the_other_examples_converge(self) -> None:
        for name, answer in (
            ("llama-stalls.txt", "34.000000"),
            ("tidy-owls.txt", "1.000000  1.000000  1.000000"),
        ):
            status, text = run("solve", example(name))
            self.assertEqual(status, 0, msg=text)
            self.assertIn(answer, text)

    def test_interpolate_prints_the_divided_differences(self) -> None:
        """Through x^2 at 0, 1 and 2 the coefficients are 0, 1 and 1, and the error is rounding."""
        status, text = run("interpolate", "x**2", "0", "2", "--nodes", "3")
        self.assertEqual(status, 0)
        self.assertIn("0.00000  0.00000  1.00000  1.00000\n", text)

    def test_interpolate_shows_the_runge_phenomenon(self) -> None:
        """With 21 nodes the error is 60 when equally spaced and 0.015 with Chebyshev nodes."""
        command = ("interpolate", "1/(1 + 25*x**2)", "-1", "1", "--nodes", "21")
        self.assertIn("Lagrange form:  6.0e+01", run(*command)[1])
        self.assertIn(
            "Lagrange form:  1.5e-02", run(*command, "--kind", "chebyshev")[1]
        )

    def test_integrate_prints_the_ratios(self) -> None:
        """Each doubling divides the error by 4 and by 16, over an interval typed as 0 and pi."""
        status, text = run("integrate", "sin(x)", "0", "pi")
        self.assertEqual(status, 0)
        self.assertIn("4.00", text)
        self.assertIn("16.01", text)

    def test_ode_with_a_formula_and_its_solution(self) -> None:
        """y' = -2 t y from 1 is exp(-t^2); the reference may be typed or come from SciPy."""
        command = ("ode", "-2*t*y", "--to", "2")
        for extra in ((), ("--exact", "exp(-t**2)")):
            status, text = run(*command, *extra)
            self.assertEqual(status, 0, msg=text)
            self.assertIn("y(2) = 0.0183", text)

    def test_a_formula_may_start_with_a_minus(self) -> None:
        """-y is a formula and -pi/2 a number, not options."""
        self.assertIn("y(1) = 0.36787", run("ode", "-y")[1])
        status, text = run("root", "-sin(x)", "--bracket", "-pi/2", "1")
        self.assertEqual(status, 0, msg=text)

    def test_ode_with_a_named_system(self) -> None:
        status, text = run("ode", "cuckoo", "--steps", "40")
        self.assertEqual(status, 0)
        self.assertIn("x' = v, v' = -x", text)

    def test_the_studies_pass(self) -> None:
        """orders and compare exit with 0 when every row agrees, and mark none as off."""
        for command in (("orders",), ("compare", "--trials", "3")):
            status, text = run(*command)
            self.assertEqual(status, 0, msg=text)
            self.assertNotIn("  off", text)
        status, text = run("stiff")
        self.assertEqual(status, 0)
        self.assertIn("2.0000 for Euler and 2.7853 for rk4", text)

    def test_the_charts_are_svg_files_and_the_same_every_time(self) -> None:
        """plot writes each chart, root --plot the tangents, and two runs give the same bytes."""
        with tempfile.TemporaryDirectory() as folder:
            first, second = Path(folder, "a"), Path(folder, "b")
            status, text = run("plot", "--folder", str(first))
            self.assertEqual(status, 0, msg=text)
            names = sorted(f"{name}.svg" for name in CHART_NAMES)
            self.assertEqual(sorted(p.name for p in first.iterdir()), names)
            for path in first.iterdir():
                self.assertTrue(ElementTree.parse(path).getroot().tag.endswith("svg"))
            run("plot", "roots", "stiff", "--folder", str(second))
            for name in ("roots.svg", "stiff.svg"):
                self.assertEqual(
                    (first / name).read_bytes(), (second / name).read_bytes()
                )
            status, _ = run("root", DUCK, "--start", "0.15", "--plot", folder)
            self.assertEqual(status, 0)
            self.assertIn("svg", Path(folder, "newton.svg").read_text(encoding="utf-8"))

    def test_wrong_input_is_refused_with_what_to_do(self) -> None:
        """Each wrong request exits with a message that says what to type, and not with a traceback."""
        cases = [
            (["root", DUCK], 2, "--start X"),
            (["root", DUCK, "--method", "bisection"], 2, "--bracket A B"),
            (["root", DUCK, "--method", "secant", "--start", "1"], 2, "--start X0 X1"),
            (["root", DUCK, "--bracket", "0", "1", "--plot", "x"], 2, "--start X"),
            (["root", "x^2", "--start", "1"], 1, "x**2"),
            (["root", "x**2 + 1", "--bracket", "0", "1"], 1, "same sign"),
            (["root", "x**3 - 2*x + 2", "--start", "0"], 1, "cycle"),
            (["root", DUCK, "--start", "0"], 1, "horizontal"),
            (["solve", "no-such-file.txt"], 2, "no-such-file.txt"),
            (["interpolate", "x", "1", "0"], 2, "A < B"),
            (["interpolate", "x", "0", "1", "--nodes", "0"], 2, "at least 1 node"),
            (["interpolate", "1/x", "0", "1"], 2, "finite"),
            (["integrate", "x", "0", "1", "--panels", "10"], 2, "multiple of 16"),
            (["integrate", "1/x", "0", "1"], 1, "no finite value at x = 0"),
            (["ode", "y**2", "--to", "2"], 2, "earlier --to"),
            (["ode", "y", "--to", "-1"], 2, "must come after"),
            (["ode", "rumour", "--steps", "0"], 2, "at least 1"),
            (["plot", "pie"], 2, "no chart 'pie'"),
            (["compare", "--trials", "0"], 2, "at least 1"),
        ]
        for argv, code, message in cases:
            status, text = run(*argv)
            self.assertEqual(status, code, msg=(argv, text))
            self.assertIn(message, text, msg=argv)

    def test_the_demo_plays_every_scene_and_checks_it(self) -> None:
        """The demo plays nine scenes without input and ends with every check passed, in plain ASCII."""
        status, text = run("demo")
        self.assertEqual(status, 0, msg=text)
        self.assertEqual(text.count("   checked: "), 9)
        self.assertNotIn("FAILED", text)
        self.assertTrue(text.rstrip().endswith("All 9 scenes checked."))
        self.assertTrue(text.isascii())
        self.assertNotIn("\033[", text)

    def test_python_dash_m_runs_and_honours_no_color(self) -> None:
        """python -m numerical_methods runs as a program, and NO_COLOR alone turns the colours off."""
        result = subprocess.run(
            [sys.executable, "-m", "numerical_methods", "root", DUCK, "--start", "1"],
            cwd=WORK,
            env={**os.environ, "NO_COLOR": "1"},
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertIn("after 5 iterations", result.stdout)
        self.assertNotIn("\033[", result.stdout)


if __name__ == "__main__":
    unittest.main()
