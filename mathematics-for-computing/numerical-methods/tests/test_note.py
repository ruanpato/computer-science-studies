"""Every number and every chart of the concept note mathematics-for-computing/notes/numerical-methods.md, in both
languages, computed again."""

import math
import re
import unittest
from pathlib import Path

import numpy as np

from numerical_methods import (
    bisection,
    chebyshev,
    equispaced,
    euler,
    lebesgue_constant,
    newton,
    problems,
    rk4,
    secant,
    simpson,
    studies,
    trapezoid,
)
from numerical_methods.ode import adaptive

NOTES = Path(__file__).resolve().parents[2] / "notes"
ENGLISH = (NOTES / "numerical-methods.md").read_text(encoding="utf-8")
PORTUGUESE = (NOTES / "numerical-methods.pt-BR.md").read_text(encoding="utf-8")


def power(value: float, digits: int = 1) -> str:
    """The way the note writes a small or a large number in LaTeX."""
    mantissa, exponent = f"{value:.{digits}e}".split("e")
    return rf"{mantissa} \times 10^{{{int(exponent)}}}"


def charts(text: str) -> list[list[list[float]]]:
    """The lines of each Mermaid chart."""
    blocks = re.findall(r"```mermaid\nxychart-beta\n(.*?)```", text, re.DOTALL)
    return [
        [
            [float(v) for v in line.split(",")]
            for line in re.findall(r"line \[(.*?)\]", block)
        ]
        for block in blocks
    ]


class Note(unittest.TestCase):
    def assert_says(self, *numbers: str) -> None:
        """The English note has each number, and the Portuguese one has it with a comma, in or out of a formula."""
        for number in numbers:
            self.assertIn(number, ENGLISH)
            plain, formula = number.replace(".", ","), number.replace(".", "{,}")
            self.assertTrue(plain in PORTUGUESE or formula in PORTUGUESE, number)

    def assert_drawn(self, line: list[float], errors: list[float]) -> None:
        """log10 of the errors, to one decimal; where only rounding is left, to one unit."""
        self.assertEqual(len(line), len(errors))
        for drawn, error in zip(line, errors, strict=True):
            exact = math.log10(max(error, 1e-16))
            self.assertLess(abs(drawn - exact), 0.06 if error > 1e-12 else 1.0)

    def test_both_languages_draw_the_same_charts(self) -> None:
        self.assertEqual(len(charts(ENGLISH)), 5)
        self.assertEqual(charts(ENGLISH), charts(PORTUGUESE))
        for pattern in (
            r"(?m)^#+ ",
            r"(?m)^\| ",
            r"(?m)^\$\$$",
            r"(?m)^- ",
            r"(?m)^\d\. ",
        ):
            self.assertEqual(
                len(re.findall(pattern, ENGLISH)), len(re.findall(pattern, PORTUGUESE))
            )

    def test_roots(self) -> None:
        curves = {curve.name: curve.errors for curve in studies.root_curves()}
        halves, chords, tangents = charts(ENGLISH)[0]
        self.assert_drawn(halves, curves["bisection"][:5])
        self.assert_drawn(chords, curves["secant"][1:6])
        self.assert_drawn(tangents, curves["newton"][1:6])
        run = newton(problems.duck, problems.duck_slope, 1.0)
        for step, error in zip(run.steps[:3], curves["newton"][1:4], strict=True):
            self.assert_says(f"{step.x:.15f}", power(error))
        self.assert_says(f"{problems.DUCK_DEPTH:.15f}")
        self.assertEqual(bisection(problems.duck, 0.0, 1.0).iterations, 40)
        constant = abs(
            (6 * problems.DUCK_DEPTH - 6) / 2 / problems.duck_slope(problems.DUCK_DEPTH)
        )
        self.assert_says(
            f"{constant:.3f}",
            power(curves["newton"][2], 2),
            power(curves["newton"][3], 2),
        )
        self.assertAlmostEqual(
            constant * curves["newton"][2] ** 2 / curves["newton"][3], 1, places=3
        )
        for middle in (0.5, 0.75, 0.625):
            self.assert_says(str(middle), f"{abs(problems.duck(middle)):.3f}")
        double = curves["newton, double root"]
        self.assertEqual(len(double) - 1, 27)
        self.assertEqual(f"{double[-1]:.0e}", "5e-09")
        run = secant(lambda x: x * x - 2, 1.0, 2.0)
        self.assertLess(abs(run.steps[5].x - math.sqrt(2)), 1e-15)
        self.assertGreater(abs(run.steps[4].x - math.sqrt(2)), 1e-15)

    def test_the_limit_of_newton_on_the_arctangent(self) -> None:
        """The point sent to its opposite solves 2x = (1 + x^2) atan x."""
        limit = bisection(lambda x: math.atan(x) * (1 + x * x) - 2 * x, 1.0, 2.0).root
        self.assert_says(f"{limit:.4f}")

    def test_gauss_seidel(self) -> None:
        self.assert_says(
            f"{problems.stalls_radius(8):.4f}", f"{problems.stalls_radius(16):.4f}"
        )
        study = studies.sweep_study(16)
        (line,) = charts(ENGLISH)[1]
        self.assert_drawn(line, study.curve.errors[:1201:100])
        self.assertTrue(950 < study.curve.turning[0] < 1010)
        self.assert_says(f"{abs(100 * math.log10(study.radius)):.2f}")
        for n in (16, 100):
            per_digit = -1 / math.log10(problems.stalls_radius(n))
            self.assertAlmostEqual(per_digit / (n + 1) ** 2, 0.23, places=2)

    def test_interpolation(self) -> None:
        counts = (6, 10, 14, 20, 30, 60)
        for kind in ("equispaced", "chebyshev"):
            curve = studies.interpolation_curve(problems.runge, kind, counts)
            for error in curve.errors:
                short = f"{float(f'{error:.1e}'):g}"
                self.assert_says(power(error) if error > 1e4 or error < 1e-3 else short)
        counts = (2, 6, 10, 14, 20, 30, 40, 50, 60)
        for line, kind in zip(
            charts(ENGLISH)[2], ("equispaced", "chebyshev"), strict=True
        ):
            curve = studies.interpolation_curve(np.exp, kind, counts)
            self.assert_drawn(line, curve.errors)
        t = studies.GRID
        self.assert_says(f"{lebesgue_constant(equispaced(-1, 1, 20), t):.0f}")
        self.assert_says(f"{lebesgue_constant(equispaced(-1, 1, 30), t) / 1e6:.1f}")
        for n in (20, 30):
            self.assert_says(f"{lebesgue_constant(chebyshev(-1, 1, n), t):.1f}")

    def test_quadrature(self) -> None:
        exact = math.expm1(1)
        for n in (2, 4, 8):
            for rule in (trapezoid, simpson):
                value = rule(np.exp, 0, 1, n)
                self.assert_says(f"{value:.9f}", power(abs(value - exact)))
        estimate = (simpson(np.exp, 0, 1, 8) - simpson(np.exp, 0, 1, 4)) / 15
        self.assert_says("-" + power(abs(estimate)))
        rows = charts(ENGLISH)[3]
        for line, curve in zip(
            rows,
            (
                studies.quadrature_curve("trapezoid", largest=16),
                studies.quadrature_curve("simpson", np.float32, 16),
                studies.quadrature_curve("simpson", largest=16),
            ),
            strict=True,
        ):
            self.assertEqual(curve.counts[::2][-1], 32768)
            self.assert_drawn(line, curve.errors[::2])
        self.assertAlmostEqual(2**1.5, 2.83, places=2)

    def test_the_rumour(self) -> None:
        f, exact = problems.RUMOUR.f, problems.RUMOUR.exact
        self.assert_says(*(f"{v:.4f}" for v in euler(f, 0, 0.05, 1, 2).y[1:]))
        self.assert_says(*(f"{v:.4f}" for v in exact(np.array([0.5, 1.0]))))
        self.assert_says(*(f"{v:.4f}" for v in rk4(f, 0, 0.05, 1, 2).y[1:]))
        self.assert_says(f"{euler(f, 0, 0.05, 1, 8).y[-1]:.4f}")
        curves = (
            studies.ode_curve("euler", dtype=np.float16),
            studies.ode_curve("euler"),
            studies.ode_curve("rk4", dtype=np.float32),
            studies.ode_curve("rk4"),
        )
        for line, curve in zip(charts(ENGLISH)[4], curves, strict=True):
            self.assertEqual(curve.counts[-1], 4096)
            self.assert_drawn(line, curve.errors)

    def test_the_best_steps(self) -> None:
        for method, dtype, order, steps in (
            ("euler", np.float16, 1, 256),
            ("rk4", np.float32, 4, 128),
            ("rk4", np.float64, 4, 8192),
        ):
            eps = float(np.finfo(dtype).eps)
            curve = studies.ode_curve(
                method, dtype=dtype, largest=14 if steps > 999 else 12
            )
            self.assertEqual(curve.turning[0], steps)
            self.assert_says(power(eps), f"{eps ** (1 / (order + 1)):.2g}")
            self.assert_says(f"4/{steps} = {4 / steps:.2g}")

    def test_the_thermostat(self) -> None:
        self.assert_says(f"{studies.stability_limit('rk4'):.4f}")
        for row in studies.stiff_table((30, 37, 45, 51)):
            self.assert_says(f"| {row.steps} | {row.product:.3f} |")
            for error in row.errors.values():
                self.assert_says(f"${error:.1f}$" if 1 < error < 10 else power(error))

    def test_the_adaptive_rumour(self) -> None:
        p = problems.RUMOUR
        run = adaptive(p.f, p.t0, p.y0, p.t1, 1e-6, 1e-8)
        self.assertEqual(run.steps, 21)
        widths = np.diff(run.t)
        self.assertEqual(
            (f"{widths.min():.3f}", f"{widths.max():.1f}"), ("0.005", "0.3")
        )


if __name__ == "__main__":
    unittest.main()
